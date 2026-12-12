# Revisión de las pruebas del 30 de noviembre de 2026

Equipo Linux con Intel Core i5-1035G1 y 10 GiB de RAM. Ollama 0.40.6 reportó 100 % CPU. La prueba usó `llama3.2:latest` con contexto configurado de 4096 tokens y tope de 240 tokens de salida.

| Caso de inferencia | Revisión del contenido | Duración |
| --- | --- | ---: |
| Explicación de Python | Parcial. Define bien la mutabilidad. Añade cambios que no se pidieron y un comentario explica mal la reasignación de una tupla. | 23,279 s |
| Diagnóstico de un error | Explica el tipo de error y aplica `len(str(42))` en una función, con resultado 2. | 13,612 s |
| Métodos HTTP | Aplica GET para consultar libros y POST para registrar uno. | 7,638 s |
| Primer turno | Define `calcular_total` y usa `sum(precios)`. Añade un ejemplo fuera del formato solicitado. | 12,446 s |
| Pregunta de seguimiento | Conserva el nombre y descuenta una sola vez después de sumar. | 4,045 s |

La columna `criterio_automatico` en el JSON comprueba el estado HTTP y patrones básicos. La tabla anterior añade revisión manual. En una ronda inicial ambigua, el modelo propuso calcular el valor absoluto para corregir `len(42)`. La consulta final explicitó el objetivo de contar dígitos.

En Chromium se comprobó una consulta real adicional, la copia del código, el reinicio del historial y el ajuste a 390 px de ancho. La pantalla se capturó con Ollama en funcionamiento. Una instancia temporal con Ollama inaccesible devolvió HTTP 503.
