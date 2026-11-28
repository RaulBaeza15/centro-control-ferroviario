# Collector (etapa 1): que hace y por que

Ejecutar desde la raiz del repo: `python src2/collector_con_prints.py`
(imprime cada paso y guarda ejemplos en `src2/salida_ejemplo.txt`)

| Paso | Entrada | Proceso | Salida |
|---|---|---|---|
| 1 Pedir | URL de la API /fleet | requests/urllib con User-Agent, JSON a diccionario | diccionario con la lista "trains" |
| 2 Limpiar | lista de trenes | quedarse con 9 campos, descartar sin id o sin posicion | lista de tuplas limpias |
| 3 Crear BD | nada | CREATE TABLE IF NOT EXISTS snapshots (SQLite) | data/red.db listo |
| 4 Insertar | tuplas limpias + hora de captura | INSERT OR IGNORE | filas nuevas |
| 5 Comprobar | la base | SELECT count(*) y los 3 mas retrasados | numeros en pantalla |

## Por que una base de datos con esa tabla
- **SQLite**: un solo archivo, sin instalar servidor. Perfecto para una PEC.
- **ts**: guardamos la hora de cada captura. Asi la etapa 2 puede ver si el retraso de un tren sube o baja.
- **train_id**: identifica al tren; junto con ts forma la clave UNIQUE (un tren no se repite en la misma captura).
- **Columnas**: solo las que necesita la deteccion de retrasos (producto, origen, destino, proxima estacion, posicion, retraso).
