"""Detector (etapa 2). Desde la raiz, tras el collector: python src2/detector.py
Lee data/red.db, aplica 3 reglas y guarda el resultado en la tabla anomalies."""
import json, os, sqlite3, urllib.request
A = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(A, "..", "data", "red.db")
LOG = []
def say(t=""):
    print(t); LOG.append(str(t))
if not os.path.exists(DB):
    raise SystemExit("Falta data/red.db: ejecuta antes python src2/collector.py")
con = sqlite3.connect(DB)
say("PASO 1. LEER la ultima captura (tabla snapshots)")
ts = con.execute("SELECT max(ts) FROM snapshots").fetchone()[0]
n = con.execute("SELECT count(*) FROM snapshots WHERE ts=?", (ts,)).fetchone()[0]
say(f"  captura: {ts}, {n} trenes (solo se juzga el estado actual)")
con.executescript("""CREATE TABLE IF NOT EXISTS alerts (id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT,
station_code TEXT, alert_key TEXT, summary TEXT, UNIQUE(station_code, alert_key));
CREATE TABLE IF NOT EXISTS anomalies (id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, kind TEXT,
detail TEXT, severity TEXT, UNIQUE(ts, kind, detail));""")
new = []
say("\nPASO 2. REGLA 1: retraso individual >= 30 min (alta si >= 60)")
for t in con.execute("SELECT train_id, product, origin, destination, delay_minutes FROM snapshots "
                     "WHERE ts=? AND delay_minutes>=30 ORDER BY delay_minutes DESC", (ts,)):
    new.append((ts, "retraso_anomalo", f"{t[0]} ({t[1]}) {t[2]}->{t[3]}: {t[4]} min", "alta" if t[4] >= 60 else "media"))
r1 = len(new)
say(f"  encontrados: {r1}")
for x in new[:3]: say(f"  ejemplo [{x[3]}]: {x[2]}")
say("  por que: menos de 30 min es ruido normal; el umbral se puede ajustar")
say("\nPASO 3. REGLA 2: propagacion (3+ trenes con retraso >= 15 hacia la misma estacion)")
for r in con.execute("SELECT next_station, count(*) c, group_concat(train_id) FROM snapshots WHERE ts=? "
                     "AND delay_minutes>=15 AND next_station IS NOT NULL GROUP BY next_station "
                     "HAVING c>=3 ORDER BY c DESC", (ts,)):
    new.append((ts, "propagacion", f"{r[1]} trenes retrasados hacia {r[0]}: {r[2]}", "alta"))
r2 = len(new) - r1
say(f"  focos: {r2}")
for x in new[r1:r1 + 2]: say(f"  ejemplo [{x[3]}]: {x[2][:150]}")
say("  por que: varios trenes al mismo sitio = problema de la red, no de un tren")
say("\nPASO 4. REGLA 3: incidencias activas en estaciones clave (API /stations/<codigo>/alerts)")
for code, name in {"60000": "Madrid Atocha", "71801": "Barcelona Sants", "17000": "Sol"}.items():
    try:
        rq = urllib.request.Request(f"https://radardetrenes.com/api/v1/stations/{code}/alerts",
                                    headers={"User-Agent": "curl/8.0"})
        obs = json.load(urllib.request.urlopen(rq, timeout=20)).get("observations", [])
    except Exception as e:
        say(f"  {name}: no se pudo leer ({e})"); continue
    say(f"  {name}: {len(obs)} incidencias")
    for a in obs:
        txt = a.get("text") or a.get("summary") or json.dumps(a, ensure_ascii=False)[:100]
        con.execute("INSERT OR IGNORE INTO alerts (ts,station_code,alert_key,summary) VALUES (?,?,?,?)",
                    (ts, code, str(a.get("id") or txt[:100]), txt))
        new.append((ts, "incidencia", f"{name}: {txt[:150]}", "media")); say(f"    {txt[:100]}")
r3 = len(new) - r1 - r2
say("\nPASO 5. GUARDAR en anomalies (INSERT OR IGNORE: sin duplicados)")
b = con.execute("SELECT count(*) FROM anomalies").fetchone()[0]
con.executemany("INSERT OR IGNORE INTO anomalies (ts,kind,detail,severity) VALUES (?,?,?,?)", new)
con.commit()
d = con.execute("SELECT count(*) FROM anomalies").fetchone()[0]
say(f"  antes={b} despues={d} nuevas={d-b}")
say(f"\nRESUMEN: retrasos={r1} propagaciones={r2} incidencias={r3}")
open(os.path.join(A, "salida_ejemplo_detector.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
