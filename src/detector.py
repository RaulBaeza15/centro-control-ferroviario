"""
Detector de anomalias - Etapa 2.

Que hace: lee las capturas de la base de datos y marca situaciones relevantes.

Entradas: tablas snapshots y alerts de data/red.db
Salidas:  filas en la tabla anomalies (tipo, detalle, gravedad)

Reglas sugeridas (ajusta los umbrales y justifica tu eleccion):
1. Retraso anomalo: un tren con retraso >= 30 minutos
2. Propagacion: varios trenes retrasados hacia la misma estacion o corredor
3. Incidencia: aviso activo en una estacion vigilada
"""

# TODO: escribe aqui tu codigo
