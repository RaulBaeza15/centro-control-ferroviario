# Centro de control ferroviario con agente de consulta

Aplicacion que monitoriza en casi tiempo real la red ferroviaria espanola, detecta situaciones anomalas
(retrasos fuertes, propagacion de retrasos, incidencias en estaciones clave) y permite consultar en
lenguaje natural tanto el estado actual como los protocolos de actuacion, citando la fuente.

## Arquitectura

```
RadarDeTrenes API -> collector -> SQLite (data/red.db) -> detector -> tabla anomalies
                                        |                       |
                                        +---- agente (herramientas de solo lectura + RAG de protocolos)
                                                        |
                                           FastAPI (src/app.py) -> panel web (mapa, anomalias, consulta, metricas)
```

| Modulo | Funcion |
|---|---|
| `src/collector.py` | descarga, limpia (descarta registros sin id o posicion) y guarda cada captura |
| `src/detector.py` | 3 reglas explicables: retraso >= 30 min, propagacion (3+ trenes hacia la misma estacion), incidencias activas |
| `src/rag.py` | recupera fragmentos de `data/protocolos/*.md` (TF-IDF simplificado) y conserva su fuente |
| `src/agent.py` | agente con 4 herramientas de solo lectura y guardrails (tema, solo lectura, limite de herramientas, citar fuentes, no inventar) |
| `src/db.py` (`agent_log`) | registro de mensajes entre agentes (Recolector, Detector, Guardian, Documentalista, Agente de consulta), visible en el panel y en `/api/agentes` |
| `src/metrics.py` | metricas del sistema (peticiones, latencias p95, errores), del agente y del dato de la red |
| `src/app.py` + `web/index.html` | API REST y panel: mapa con Leaflet, anomalias, consulta, monitorizacion |

## Ejecucion

```bash
pip install -r requirements.txt
python -m src.collector          # una captura (usa --loop para repetir cada 2 min)
python -m src.detector           # calcula anomalias
python -m src.app                # http://127.0.0.1:8000
python -m pytest -q              # pruebas (no necesitan red)
```

Con contenedores, un solo comando: `docker compose up --build` y abrir http://localhost:8000.

## Decisiones de diseno

- **Datos**: RadarDeTrenes (API publica, sin clave, requiere cabecera User-Agent). El campo `type` de la API
  (long_distance/commuter) y `productName` (Alvia, Media Distancia...) son distintos y se guardan por separado.
- **SQLite**: un archivo, sin servidor, suficiente para el volumen. Cada captura tiene su `ts`, lo que permite ver la evolucion.
- **Detector con reglas**: explicables, baratas y reproducibles; los umbrales se configuran por variables de entorno.
- **Agente**: las herramientas (`estado_red`, `trenes_retrasados`, `anomalias`, `buscar_protocolo`) son de solo lectura.
  El enrutador por intenciones se puede sustituir por un modelo de lenguaje sin cambiar herramientas ni guardrails.
  Mejora futura documentada: conectar un LLM y embeddings en el RAG.
- **Configuracion**: variables de entorno (`.env.example`); no hay secretos en el repositorio.
- **Monitorizacion**: `/api/metricas` (JSON, visible en el panel) y `/metrics` (formato Prometheus).
- **CI**: GitHub Actions ejecuta las pruebas y construye la imagen Docker.

## Estructura

```
src/  tests/  web/  data/protocolos/  Dockerfile  docker-compose.yml  .github/workflows/ci.yml
docs/ enunciado     src2/ material de aprendizaje paso a paso (con prints y explicaciones)
```

Datos: RadarDeTrenes (https://radardetrenes.com/docs). Ver sus condiciones de uso y atribucion.
