"""
Detector de anomalias - Etapa 2 (esqueleto, reglas explicables).

Idea: antes de meter IA, definimos con reglas claras que cuenta como
"situacion relevante". Luego el agente de IA usara estas senales como
herramientas y razonara sobre ellas.

Entradas: tablas snapshots y alerts de data/red.db.
Salidas:  filas en la tabla anomalies (tipo, detalle, gravedad).
"""
import sqlite3

DB = "data/red.db"
UMBRAL_RETRASO = 30      # minutos para considerar un retraso anomalo
UMBRAL_PROPAGACION = 3   # n de trenes retrasados en el mismo corredor

def init(conn):
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS anomalies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts TEXT, kind TEXT, detail TEXT, severity TEXT,
        UNIQUE(ts, kind, detail)
    );""")

def detectar(conn):
    ts = conn.execute("SELECT max(ts) FROM snapshots").fetchone()[0]
    nuevas = []
    # 1) Retraso anomalo individual
    for t in conn.execute(
        "SELECT train_id, product, origin, destination, delay_minutes FROM snapshots "
        "WHERE ts=? AND delay_minutes>=?", (ts, UMBRAL_RETRASO)):
        sev = "alta" if t[4] >= 60 else "media"
        nuevas.append((ts, "retraso_anomalo",
            f"{t[0]} ({t[1]}) {t[2]}->{t[3]}: {t[4]} min", sev))
    # 2) Propagacion: varios trenes retrasados con la misma proxima estacion
    for row in conn.execute(
        "SELECT next_station, count(*) c, group_concat(train_id) FROM snapshots "
        "WHERE ts=? AND delay_minutes>=? AND next_station IS NOT NULL "
        "GROUP BY next_station HAVING c>=?", (ts, UMBRAL_RETRASO // 2, UMBRAL_PROPAGACION)):
        nuevas.append((ts, "propagacion",
            f"{row[1]} trenes retrasados hacia {row[0]}: {row[2]}", "alta"))
    # 3) Incidencias activas
    for a in conn.execute("SELECT station_code, summary FROM alerts WHERE ts=?", (ts,)):
        nuevas.append((ts, "incidencia", f"Estacion {a[0]}: {a[1]}", "media"))
    conn.executemany(
        "INSERT OR IGNORE INTO anomalies (ts, kind, detail, severity) VALUES (?,?,?,?)", nuevas)
    conn.commit()
    return nuevas

if __name__ == "__main__":
    conn = sqlite3.connect(DB)
    init(conn)
    for n in detectar(conn):
        print(f"[{n[3]:>5}] {n[1]}: {n[2]}")
