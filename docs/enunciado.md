Entrega de Evaluación Continua: Centro de control ferroviario con IA agéntica para la red ferroviaria Española . Descripción del problema
 En octubre de 2026 se produjo un accidente en la red ferroviaria española que volvió a poner sobre la mesa una pregunta básica: ¿quién ve, en tiempo real y de forma comprensible, cómo está funcionando la red? La información existe, pero está repartida entre fuentes distintas (posiciones de los trenes, retrasos, incidencias de infraestructura, avisos de operadores) y cada una se consulta por separado, con formatos y ritmos diferentes. Monitorizar el estado de la red implica responder de forma continua a preguntas como: qué trenes circulan ahora y dónde están, cuáles acumulan retraso y si ese retraso es puntual o se propaga, qué incidencias están activas y a qué servicios afectan, y qué protocolo o criterio aplica ante cada situación. Hacerlo a mano no escala: la red mueve miles de circulaciones al día y una persona operadora no puede revisar todas las señales a la vez.

Referencia:
 Como punto de partida tomamos Trenes.pro (https://trenes.pro/), una web creada por un joven aficionado a las cámaras analógicas y a la inteligencia artificial. Muestra un mapa interactivo con los trenes en circulación (AVE, Avlo, Avant, Alvia, Euromed, Intercity, media distancia y regionales), indica los retrasos con códigos de color, lista las llegadas con demora y recoge las incidencias de la red según datos de Adif. Trenes.pro demuestra que con datos abiertos se puede construir una visión útil de la red. Sin embargo, es una herramienta de consulta: muestra lo que ocurre, pero no interpreta ni prioriza. Falta una capa que detecte situaciones anómalas, las explique, consulte los procedimientos aplicables y proponga acciones a quien opera.

Objetivo
 Diseñar y desarrollar un centro de control ferroviario asistido por IA agéntica que ayude a monitorizar el estado de la red española, detecte anomalías en retrasos e incidencias y permita consultar en lenguaje natural tanto el estado actual como la documentación de procedimientos.

Solución requerida
 La solución debe ser una aplicación que integre, como mínimo, los siguientes componentes:
- Datos: lectura de datos a tiempo real y/o almacenados en local, que hayan sido previamente procesados y limpiados para ser consumidos por la aplicación.
- Agentes: uno o varios agentes de IA que analicen los datos de la red, detecten situaciones relevantes (retrasos anómalos, incidencias que afectan a varios servicios) y razonen sobre ellas usando herramientas. Debe haber límites claros sobre lo que pueden responder y hacer ( guardrails ).
- RAG: una base de conocimiento con documentación (por ejemplo, manuales o protocolos de actuación) sobre la que los agentes recuperen información para fundamentar sus respuestas y citar la fuente.
- UI: una interfaz de usuario con un panel de estado de la red (mapa, retrasos, incidencias, alertas) y un modo de consulta en lenguaje natural.
- Monitorización: métricas del propio sistema (peticiones, latencias, errores, uso del modelo) y del dato de la red, visibles en un panel de seguimiento.
- Contenedores (opcional): empaquetar la aplicación y sus servicios para poder ejecutarla con un único comando.
- CI/CD e IaC (opcional): automatizar las pruebas y el despliegue con un pipeline de CI/CD y definir la infraestructura como código. Se pueden usar las herramientas vistas en la asignatura. El stack tecnológico es de libre elección, siempre que se justifique en el documento.

Fuentes de datos
 Como sugerencia, se pueden utilizar las siguientes fuentes gratuitas de datos ferroviarios, algunas de ellas en tiempo real. Se recomienda leer la documentación de cada API antes de diseñar la solución, en especial los límites de uso y las condiciones de atribución.
- Renfe Data (portal oficial): portal de datos abiertos de Renfe con varios conjuntos de datos y formatos, entre ellos incidencias y avisos de Cercanías en GTFS-RT y JSON. https://data.renfe.com/
- RadarDeTrenes (API REST): API pública y gratuita, sin clave, con la posición de los trenes en circulación, los tableros de salidas y llegadas de las estaciones y estadísticas de puntualidad. Documentación: https://radardetrenes.com/docs. API: https://radardetrenes.com/api/v1
- Trenalia (API REST): datos abiertos de Renfe y Adif en JSON, con especificación OpenAPI. Documentación: https://trenalia.org/api. API: https://trenalia.org/api/v1. OpenAPI: https://trenalia.org/openapi.json

Entrega
 La entrega consta de dos elementos:
- Enlace al repositorio de GitHub: con el código de la aplicación. Debe estar organizado de forma modular y seguir buenas prácticas de desarrollo (estructura clara, separación de responsabilidades, gestión de dependencias, configuración y secretos fuera del código, pruebas y README). Comprueba que el repositorio es público o que el profesorado tiene acceso.
- Documento explicativo: redactado por el alumno o la alumna (no por una IA), en el que se explique qué hace la herramienta y cómo se ha desarrollado: decisiones de diseño, tecnologías elegidas y su justificación, y dificultades encontradas.

Carácter de la actividad
 Esta actividad es obligatoria y supone el 40 % de la nota de la asignatura.


INFORMACION DE LA TAREA EN EL CAMPUS (Blackboard/MyUCJC)
--------------------------------------------------------
Fecha de entrega de la evaluacion: 20/12/2026, 23:59 (CET).
No se puede entregar el trabajo ni realizar un nuevo intento despues de la fecha.
Intentos: 2 restantes. Puntuacion maxima: 10 puntos.
El accidente citado en el enunciado es el de Urda (Toledo), octubre de 2026.
