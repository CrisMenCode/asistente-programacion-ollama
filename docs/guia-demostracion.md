# Guía de demostración

## Problema y objetivo

Cuando aparece un error de sintaxis o una duda básica, un aprendiz necesita entender la causa y ver un ejemplo que pueda revisar. El objetivo es ofrecer esa orientación en español mediante un asistente que funciona con un modelo disponible en la propia máquina.

## Cómo explicarlo

El navegador envía la pregunta por `POST /api/preguntar`. Pydantic valida el JSON y el cliente agrega el mensaje de sistema y el historial reciente. Ollama recibe ese conjunto por `POST /api/chat` y ejecuta Llama 3.2 localmente. FastAPI entrega el texto, el modelo, el tiempo y el indicador de respuesta completa. El navegador muestra los bloques de código como texto que se puede copiar.

La versión 3B disponible en Ollama ocupa alrededor de 2 GB en disco. Se reutilizaron los pesos preentrenados. El comportamiento del tutor se ajustó con el mensaje de sistema. La API usa una ventana configurada de 4096 tokens, un tope de 240 tokens de salida y una inferencia simultánea. Mantener el modelo hasta dos minutos en memoria reduce el costo de recargarlo entre preguntas cercanas.

## Demostración

1. Abre el asistente y muestra el estado **Ollama conectado**.
2. Escribe «len(42) causa TypeError. Quiero contar los dígitos de 42. Explica por qué ocurre y muestra cómo obtener 2». Explica que el código se ofrece como ejemplo y que hay que verificarlo.
3. Envía una pregunta de seguimiento que use la respuesta previa. Puedes pedir «Muéstrame la alternativa con una lista».
4. Abre `/docs` o `/openapi.json` y señala el esquema de entrada y salida. La interfaz envía ese mismo JSON al servicio.
5. Muestra la evidencia de la consulta válida, una respuesta HTTP 422 por entrada vacía y una HTTP 503 por Ollama inaccesible.

## Preguntas que pueden hacerte

**¿Qué se entrenó?** Se usó Llama 3.2 preentrenado. Se diseñó el prompt y se programó la integración. Las preguntas forman parte de las pruebas.

**¿Dónde queda el historial?** La pestaña conserva los intercambios de la conversación y envía los recientes con la siguiente solicitud. Al reiniciar la conversación, se borra ese historial de la interfaz.

**¿Qué se midió?** Se comprobó la conectividad, la estructura del JSON, la validación y la pertinencia básica de las respuestas. La duración refleja las solicitudes de prueba en esta máquina.

**¿Cuál es la limitación principal?** El modelo puede cometer errores. Los resultados sirven como orientación y el código generado debe revisarse antes de usarlo.
