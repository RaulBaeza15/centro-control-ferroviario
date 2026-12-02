"""Detector de situaciones relevantes (reglas explicables).
R1 retraso anomalo individual, R2 propagacion hacia una misma estacion,
R3 incidencias activas en estaciones clave. Uso: python -m src.detector"""
from . import config, db


def retrasos_anomalos(con, ts):
    out = []
    for r in con.execute("SELECT train_id, product, origin, destination, delay_minutes FROM snapshots "
                         "WHERE ts=? AND delay_minutes>=? ORDER BY delay_minutes DESC",
                         (ts, config.UMBRAL_RETRASO)):
        sev = "alta" if r["delay_minutes"] >= config.UMBRAL_RETRASO_ALTO else "media"
        out.append(("retraso_anomalo", f"{r['train_id']} ({r['product']}) {r['origin']} -> "
                    f"{r['destination']}: {r['delay_minutes']} min", sev))
    return out


def propagaciones(con, ts):
    out = []
    for r in con.execute("SELECT next_station, count(*) c, group_concat(train_id) ids FROM snapshots "
                         "WHERE ts=? AND delay_minutes>=? AND next_station IS NOT NULL "
                         "GROUP BY next_station HAVING c>=? ORDER BY c DESC",
                         (ts, config.UMBRAL_PROPAGACION_MIN, config.UMBRAL_PROPAGACION_TRENES)):
        out.append(("propagacion", f"{r['c']} trenes con retraso hacia {r['next_station']}: {r['ids']}", "alta"))
    return out


def incidencias(con):
    return [("incidencia", f"{r['station_code']}: {r['summary'][:200]}", "media")
            for r in con.execute("SELECT station_code, summary FROM alerts")]


def detect(con, ts=None):
    """Calcula las anomalias de la ultima captura y las guarda. Devuelve las filas guardadas."""
    ts = ts or db.ultima_captura(con)
    if ts is None:
        return []
    found = retrasos_anomalos(con, ts) + propagaciones(con, ts) + incidencias(con)
    con.executemany("INSERT OR IGNORE INTO anomalies (ts,kind,detail,severity) VALUES (?,?,?,?)",
                    [(ts, *f) for f in found])
    con.commit()
    graves = sum(1 for f in found if f[2] == "alta")
    db.registrar(con, "Detector", "Agente de consulta", "anomalias calculadas",
                 f"{len(found)} anomalias ({graves} de severidad alta) en la captura {ts}")
    return found


if __name__ == "__main__":
    c = db.connect()
    res = detect(c)
    print(f"{len(res)} anomalias detectadas")
    for kind, detail, sev in res[:10]:
        print(f"  [{sev}] {kind}: {detail}")
