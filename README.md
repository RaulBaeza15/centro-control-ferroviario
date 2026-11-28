# Centro de control ferroviario con IA agéntica para la red ferroviaria española

Entrega de Evaluación Continua — Programación Avanzada (Máster en IA, UCJC).

Aplicación que monitoriza el estado de la red ferroviaria española, detecta
anomalías en retrasos e incidencias, y permite consultar en lenguaje natural
tanto el estado actual como la documentación de procedimientos.

## Estructura

- `src/collector.py` — recolector de datos: lee la API pública de RadarDeTrenes y guarda en SQLite
- `src/detector.py` — detección de anomalías: retrasos anómalos, propagación e incidencias
- `src/rag.py` — consulta de protocolos con cita de la fuente
- `src/app.py` — API y servidor de la interfaz web
- `web/` — interfaz: mapa, panel de estado de la red y chat
- `data/protocolos/` — documentación de procedimientos que usa el RAG
- `docs/` — documento explicativo de la entrega

## Datos

RadarDeTrenes (https://radardetrenes.com): API pública y gratuita con la
posición de los trenes en circulación, tableros de estaciones e incidencias.
