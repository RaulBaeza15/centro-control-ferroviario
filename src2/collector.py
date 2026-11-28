"""
Recolector CON PRINTS (version de referencia, etapa 1).
Ejecutar desde la raiz del repo:   python src2/collector.py
Imprime cada paso y guarda los ejemplos en src2/salida_ejemplo.txt
"""
import json, os, sqlite3, urllib.request
from datetime import datetime, timezone

URL = "https://radardetrenes.com/api/v1/fleet?type=all"
AQUI = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(AQUI, "..", "data", "red.db")
SALIDA = os.path.join(AQUI, "salida_ejemplo.txt")
log = []

def say(txt=""):
    print(txt)
    log.append(str(txt))

say("PASO 1. PEDIR: descargo la flota de trenes de la API")
req = urllib.request.Request(URL, headers={"User-Agent": "curl/8.0"})  # sin esto la API da 403
with urllib.request.urlopen(req, timeout=20) as r:
    say(f"  codigo HTTP: {r.status} (200 = todo bien)")
    datos = json.load(r)  # JSON -> diccionario de Python
trenes = datos["trains"]
say(f"  tipo recibido: {type(datos).__name__}; trenes recibidos: {len(trenes)}")
say("  ejemplo de UN tren tal cual llega (recortado):")
say("  " + json.dumps(trenes[0], ensure_ascii=False)[:400])

say("\nPASO 2. LIMPIAR: me quedo con los campos utiles y tiro los registros rotos")
filas, rotos = [], 0
for t in trenes:
    if not t.get("id") or t.get("latitude") is None:
        rotos += 1
        continue
    d = t.get("delayMinutes")
    filas.append((t["id"], t.get("trainCode"), t.get("productName"), t.get("originName"),
                  t.get("destinationName"), t.get("nextStationName"), t.get("type"),
                  float(t["latitude"]), float(t["longitude"]),
                  int(d) if isinstance(d, (int, float)) else None))
say(f"  validos: {len(filas)}; descartados por rotos (sin id o sin posicion): {rotos}")
say("  mismo tren ya limpio: (id, codigo, producto, origen, destino, proxima, tipo_servicio, lat, lon, retraso)")
say("  OJO: tipo_servicio = campo type de la API (long_distance/commuter), producto = productName (Media Distancia, Alvia...). Son cosas distintas: un Media Distancia puede ser long_distance en la API. Se guardan los dos tal cual, sin reclasificar.")
say("  " + str(filas[0]))

say("\nPASO 3. CREAR LA BASE DE DATOS (SQLite = un solo archivo, sin servidor)")
os.makedirs(os.path.dirname(DB), exist_ok=True)
con = sqlite3.connect(DB)
con.execute("""CREATE TABLE IF NOT EXISTS snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,        -- cuando hice la captura: asi puedo comparar el retraso en el tiempo
    train_id TEXT NOT NULL,  -- identifica el tren
    train_code TEXT, product TEXT, origin TEXT, destination TEXT, next_station TEXT, service_type TEXT,
    lat REAL, lon REAL, delay_minutes INTEGER,
    UNIQUE(ts, train_id)     -- evita duplicados: un tren una sola vez por captura
)""")
if "service_type" not in [c[1] for c in con.execute("PRAGMA table_info(snapshots)")]:
    con.execute("ALTER TABLE snapshots ADD COLUMN service_type TEXT")  # bases antiguas
say(f"  archivo: data/red.db")
say("  tabla snapshots creada (si no existia). Una fila = un tren en un instante.")

say("\nPASO 4. INSERTAR sin duplicar")
ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
antes = con.execute("SELECT count(*) FROM snapshots").fetchone()[0]
con.executemany("INSERT OR IGNORE INTO snapshots (ts,train_id,train_code,product,origin,"
                "destination,next_station,service_type,lat,lon,delay_minutes) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                [(ts, *f) for f in filas])
con.commit()
despues = con.execute("SELECT count(*) FROM snapshots").fetchone()[0]
say(f"  captura {ts}: filas antes={antes}, despues={despues}, nuevas={despues - antes}")

say("\nPASO 5. COMPROBAR con SELECT")
say(f"  trenes guardados en total: {despues}")
for fila in con.execute("SELECT train_code, product, origin, destination, delay_minutes "
                        "FROM snapshots WHERE delay_minutes IS NOT NULL "
                        "ORDER BY delay_minutes DESC LIMIT 3"):
    say(f"  mas retrasado: {fila}")
say("  tipo_servicio x producto (tal cual la API, sin reclasificar):")
for fila in con.execute("SELECT service_type, product, count(*) FROM snapshots WHERE ts=? "
                        "GROUP BY 1,2 ORDER BY 3 DESC LIMIT 6", (ts,)):
    say(f"    {fila}")
con.close()
say("\nLISTO. Ejemplos guardados en src2/salida_ejemplo.txt")
open(SALIDA, "w", encoding="utf-8").write("\n".join(log) + "\n")
