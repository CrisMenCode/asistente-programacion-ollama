# Asistente local de programación con Ollama  
Asistente local en español para consultar conceptos, entender errores y pedir ejemplos breves de código. El navegador usa FastAPI, que envía la consulta a Ollama en la misma máquina. La interfaz mantiene el historial de la conversación en la pestaña.  

## Abrir la aplicación
  
**En el Linux donde se desarrolló**, abre esta carpeta en VS Code, selecciona `.venv/bin/python` en **Python: Select Interpreter** y pulsa **F5**. En una terminal abierta en la carpeta también puedes ejecutar:  
```text
.venv/bin/python -m asistente
```  
Si vas a instalar en otro Linux, usa Python 3.14 y estos comandos desde la carpeta del proyecto:  
```text
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m asistente
```  
**En Windows**, instala Python 3.14 de 64 bits. Abre PowerShell en la carpeta del proyecto:  
```text
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m asistente
```  
Para usar **F5** en Windows, elige `.venv\Scripts\python.exe` como intérprete.  
En ambos sistemas, comprueba que Ollama esté abierto y que el modelo figure en `ollama list`. Si falta, ejecuta `ollama pull llama3.2`. Si Ollama no está corriendo, inicia la aplicación de Ollama en Windows o ejecuta `ollama serve` en una terminal separada. Abre la [interfaz local](http://127.0.0.1:8086/) y comprueba que aparece **Ollama conectado**. La interfaz y el intercambio con el modelo funcionan localmente con las dependencias y el modelo instalados. [Swagger UI](http://127.0.0.1:8086/docs) carga recursos de su CDN. También puedes consultar el [esquema OpenAPI](http://127.0.0.1:8086/openapi.json).  
El modelo probado es **Llama 3.2 3B**, identificado como `llama3.2:latest`. Si quieres probar la variante de menor tamaño, descarga `ollama pull llama3.2:1b` y arranca con `ASISTENTE_MODELO=llama3.2:1b .venv/bin/python -m asistente` en Linux. En PowerShell, asigna primero `$env:ASISTENTE_MODELO = "llama3.2:1b"`. Esta variante se ofrece como opción de configuración. Las evidencias corresponden a 3B.  

## Probar el servicio
  
- `GET /api/estado` informa si Ollama responde y si Llama 3.2 está instalado.  
- `POST /api/preguntar` recibe una pregunta y, opcionalmente, un historial formado por objetos con `pregunta` y `respuesta`. La salida incluye `respuesta`, `modelo`, `duracion_ms` y `completa`.  
- `GET /openapi.json` devuelve el contrato de la API.  
Ejemplo de cuerpo JSON para pegar en Swagger:  
```json
{"pregunta":"¿Cuál es la diferencia entre una lista y una tupla en Python?"}
```  
La pregunta admite 2000 caracteres y las respuestas previas hasta 3000 cada una. La API admite cuatro intercambios y selecciona un máximo de dos recientes que quepan en su presupuesto de caracteres. El servicio procesa una inferencia a la vez. La API responde 422 a entradas inválidas, 429 a solicitudes simultáneas, 503 si el modelo o Ollama faltan, y 504 al superar el tiempo de espera. Una respuesta marcada como incompleta alcanzó el límite de generación.  

## Código y evidencias
  
- `asistente/api.py` declara los endpoints.  
- `asistente/modelos.py` valida los cuerpos JSON con Pydantic.  
- `asistente/ollama_local.py` contiene el prompt, el historial limitado y el cliente HTTP de Ollama.  
- `asistente/web/` contiene la interfaz, su CSS y JavaScript.  
- `pruebas/verificar_api.py` ejecuta las comprobaciones con la aplicación abierta.  
- `evidencias/` contiene la captura de la interfaz y los resultados de las pruebas.  
- La [guía de demostración](docs/guia-demostracion.md) explica la integración y cómo probarla. El [informe técnico](docs/informe-tecnico.docx) reúne la documentación del proyecto.  
Para repetir la prueba real en Linux con la aplicación abierta en otra terminal:  
```text
.venv/bin/python pruebas/verificar_api.py --salida evidencias/repeticion_api.json
```  
El proyecto usa inferencia con un modelo preentrenado. Los ejemplos y los casos de prueba se usan para demostrar y evaluar el funcionamiento.  
