"use strict";

const formulario = document.querySelector("#formulario");
const pregunta = document.querySelector("#pregunta");
const conversacion = document.querySelector("#conversacion");
const aviso = document.querySelector("#aviso");
const contador = document.querySelector("#contador");
const reiniciar = document.querySelector("#reiniciar");
const enviar = formulario.querySelector("button[type=submit]");
const ejemplos = [...document.querySelectorAll("[data-pregunta]")];
const historial = [];
let ocupado = false;

function agregar(etiqueta, texto, padre) {
  const nodo = document.createElement(etiqueta);
  nodo.textContent = texto;
  padre.append(nodo);
  return nodo;
}

function contadorActual() {
  contador.textContent = Array.from(pregunta.value).length + " / 2000";
}

function mostrarAviso(texto, error = false) {
  aviso.textContent = texto;
  aviso.dataset.error = String(error);
}

async function comprobar() {
  const conexion = document.querySelector("#conexion");
  const punto = document.querySelector("#punto");
  const comprobarBoton = document.querySelector("#comprobar");
  comprobarBoton.disabled = true;
  try {
    const respuesta = await fetch("/api/estado", {cache: "no-store"});
    if (!respuesta.ok) throw new Error("API inalcanzable");
    const estado = await respuesta.json();
    document.querySelector("#modelo").textContent = estado.modelo;
    punto.dataset.estado = estado.modelo_instalado ? "lista" : "error";
    if (!estado.ollama_disponible) {
      conexion.textContent = "Ollama desconectado";
    } else {
      conexion.textContent = estado.modelo_instalado ? "Ollama conectado" : "Descarga el modelo";
    }
  } catch {
    punto.dataset.estado = "error";
    conexion.textContent = "API no disponible";
  } finally {
    comprobarBoton.disabled = false;
  }
}

function agregarParrafos(texto, destino) {
  for (const bloque of texto.trim().split(/\n\s*\n/)) {
    if (!bloque) continue;
    const parrafo = agregar("p", "", destino);
    const marcas = /(\x60([^\x60\n]+)\x60|\*\*([^*\n]+)\*\*)/g;
    let inicio = 0;
    for (const encontrado of bloque.matchAll(marcas)) {
      parrafo.append(bloque.slice(inicio, encontrado.index));
      if (encontrado[2]) agregar("code", encontrado[2], parrafo);
      else agregar("strong", encontrado[3], parrafo);
      inicio = encontrado.index + encontrado[0].length;
    }
    parrafo.append(bloque.slice(inicio));
  }
}

function agregarCodigo(lenguaje, codigo, destino) {
  const bloque = agregar("div", "", destino);
  bloque.className = "bloque";
  const cabecera = agregar("div", "", bloque);
  agregar("span", lenguaje || "Código", cabecera);
  const boton = agregar("button", "Copiar", cabecera);
  boton.type = "button";
  boton.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(codigo);
      boton.textContent = "Copiado";
    } catch {
      boton.textContent = "Selecciona el código";
    }
  });
  agregar("code", codigo, agregar("pre", "", bloque));
}

function mostrarRespuesta(datos) {
  const mensaje = agregar("article", "", conversacion);
  mensaje.className = "mensaje asistente";
  agregar("h2", "Asistente", mensaje);
  const bloques = /\x60\x60\x60([\w#+.-]*)[ \t]*\n([\s\S]*?)(?:\x60\x60\x60|$)/g;
  let inicio = 0;
  for (const bloque of datos.respuesta.matchAll(bloques)) {
    agregarParrafos(datos.respuesta.slice(inicio, bloque.index), mensaje);
    agregarCodigo(bloque[1], bloque[2].trimEnd(), mensaje);
    inicio = bloque.index + bloque[0].length;
  }
  agregarParrafos(datos.respuesta.slice(inicio), mensaje);
  const segundos = (datos.duracion_ms / 1000).toLocaleString("es", {maximumFractionDigits: 1});
  agregar("footer", datos.modelo + " · " + segundos + " s" +
    (datos.completa ? "" : " · Se alcanzó el límite de respuesta"), mensaje);
}

function bloquear(deshabilitar) {
  ocupado = deshabilitar;
  enviar.disabled = reiniciar.disabled = deshabilitar;
  pregunta.readOnly = deshabilitar;
  for (const boton of ejemplos) boton.disabled = deshabilitar;
}

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  if (ocupado) return;
  const texto = pregunta.value.trim();
  if (!texto) {
    mostrarAviso("Escribe una pregunta antes de enviarla.", true);
    pregunta.focus();
    return;
  }
  const usuario = agregar("article", "", conversacion);
  usuario.className = "mensaje usuario";
  agregar("h2", "Tú", usuario);
  agregar("p", texto, usuario);
  bloquear(true);
  mostrarAviso("Llama 3.2 está generando la respuesta…");
  try {
    const respuesta = await fetch("/api/preguntar", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({pregunta: texto, historial}),
    });
    const contenido = await respuesta.json();
    if (!respuesta.ok) {
      throw new Error(typeof contenido.detail === "string"
        ? contenido.detail
        : "Revisa que la pregunta y el historial tengan la longitud permitida.");
    }
    mostrarRespuesta(contenido);
    if (Array.from(contenido.respuesta).length <= 3000) {
      historial.push({pregunta: texto, respuesta: contenido.respuesta});
      if (historial.length > 2) historial.shift();
    } else {
      historial.length = 0;
    }
    pregunta.value = "";
    contadorActual();
    mostrarAviso("");
  } catch (error) {
    usuario.remove();
    const mensaje = error instanceof TypeError ? "No se pudo conectar con la API." : error.message;
    mostrarAviso(mensaje, true);
  } finally {
    bloquear(false);
    pregunta.focus({preventScroll: true});
    formulario.scrollIntoView({block: "nearest"});
  }
});

for (const boton of ejemplos) {
  boton.addEventListener("click", () => {
    pregunta.value = boton.dataset.pregunta;
    mostrarAviso("");
    contadorActual();
    pregunta.focus();
  });
}
reiniciar.addEventListener("click", () => {
  historial.length = 0;
  conversacion.replaceChildren();
  pregunta.value = "";
  contadorActual();
  mostrarAviso("");
  pregunta.focus();
});
pregunta.addEventListener("input", contadorActual);
pregunta.addEventListener("keydown", (evento) => {
  if (evento.key === "Enter" && (evento.ctrlKey || evento.metaKey)) formulario.requestSubmit();
});
document.querySelector("#comprobar").addEventListener("click", comprobar);
comprobar();
