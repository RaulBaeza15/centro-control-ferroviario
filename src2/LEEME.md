# src2: como funciona cada archivo

Orden de ejecucion, siempre desde la raiz del repo (cada script imprime sus pasos):

1. `python src2/collector.py`  guarda trenes en data/red.db y ejemplos en src2/salida_ejemplo.txt
2. `python src2/detector.py`   lee red.db, aplica 3 reglas y guarda la tabla anomalies (src2/salida_ejemplo_detector.txt)
3. `python src2/rag.py "pregunta"`  busca en src2/protocolos/*.md (src2/salida_ejemplo_rag.txt)
4. `python src2/app.py`  (antes `pip install fastapi uvicorn`) abre http://127.0.0.1:8000

| Etapa | Entrada | Proceso | Salida | Por que |
|---|---|---|---|---|
| Collector | API radardetrenes.com/api/v1/fleet (con User-Agent curl/8.0) | descargar, quedarse con los campos utiles, guardar | tabla snapshots en data/red.db | separar la captura de datos del analisis; se puede repetir cada minuto |
| Detector | snapshots + alertas de 3 estaciones | R1 retraso >= 30 min; R2 3+ trenes retrasados al mismo destino; R3 incidencias activas | tabla anomalies (kind, detail, severity) | reglas explicables y baratas; la IA no inventa |
| RAG | pregunta + protocolos .md | trocear en parrafos, puntuar por palabras en comun, devolver los mejores con su fuente | fragmentos con fuente | la respuesta se apoya en documentos reales y citables |
| App | red.db + RAG | FastAPI: /api/estado, /api/trenes, /api/anomalias, POST /api/pregunta y una pagina en / | JSON y web | une todo para que un operador lo use |

La puntuacion del RAG es la version simple (palabras compartidas). Se puede cambiar por embeddings sin tocar el resto.
