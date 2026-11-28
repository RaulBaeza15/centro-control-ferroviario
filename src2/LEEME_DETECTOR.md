# Detector (etapa 2): que hace y por que

Ejecutar desde la raiz, despues del collector:
`python src2/collector_con_prints.py` y luego `python src2/detector_con_prints.py`

**Idea**: antes de usar IA, definimos con reglas claras que es una "situacion relevante". La IA (etapa 4) usara estas senales como herramientas y las explicara.

| Paso | Entrada | Proceso | Salida |
|---|---|---|---|
| 1 Leer | tabla snapshots | coger la ultima captura (max ts) | trenes actuales |
| 2 Regla 1 | trenes actuales | retraso >= 30 min; alta si >= 60 | anomalias "retraso_anomalo" |
| 3 Regla 2 | trenes retrasados >= 15 min | agrupar por proxima estacion; 3 o mas = propagacion | anomalias "propagacion" |
| 4 Regla 3 | API de alertas de 3 estaciones clave | leer incidencias activas | anomalias "incidencia" + tabla alerts |
| 5 Guardar | lista de anomalias | INSERT OR IGNORE en anomalies | filas nuevas |
| 6 Resumen | tabla anomalies | contar por gravedad | texto en pantalla |

**Por que reglas y no IA aqui**: son explicables (puedes decir exactamente por que saltó una alerta), baratas y no inventan nada. Los umbrales (30 min, 3 trenes) son parametros que se pueden ajustar.
**Tabla anomalies**: kind (tipo), detail (frase legible), severity (alta/media), ts (cuando se detecto). Guardarlo permite que la app (etapa 4) lo muestre sin recalcular.
