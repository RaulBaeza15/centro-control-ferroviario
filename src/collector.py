"""
Recolector de datos - Etapa 1.

Que hace: pide los trenes en circulacion a la API publica de RadarDeTrenes,
limpia los registros y los guarda en SQLite (data/red.db).

Entradas:  JSON de https://radardetrenes.com/api/v1/fleet
Salidas:   filas en la tabla snapshots de data/red.db

Pasos para completarlo:
1. Pedir /fleet con requests.get y pasar la respuesta a diccionario con .json()
2. Quedarse con los campos utiles de cada tren (id, producto, origen, destino,
   proxima estacion, posicion, retraso) y descartar los registros rotos
3. Crear la tabla snapshots si no existe (sqlite3)
4. Insertar evitando duplicados (mismo tren en la misma captura, una sola vez)
5. Comprobar con un SELECT count que se guardaron
"""
#prueba de modificacion
# TODO: escribe aqui tu codigo siguiendo los pasos de arriba
