"""Recolector: descarga la flota de RadarDeTrenes, la limpia y la guarda en SQLite.
Uso:  python -m src.collector            (una captura)
      python -m src.collector --loop     (una captura cada COLLECT_EVERY_SECONDS)"""
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone

from . import config, db


def _get(path):
    req = urllib.request.Request(config.API_BASE + path, headers={"User-Agent": config.USER_AGENT})
    with urllib.request.urlopen(req, timeout=config.HTTP_TIMEOUT) as r:
        return json.load(r)


def fetch_fleet():
    return _get("/fleet?type=all")["trains"]


def clean(trains):
    """Se queda con los campos utiles y descarta registros sin id o sin posicion.
    Devuelve (filas, descartados). 'type' (long_distance/commuter) y 'productName'
    (Alvia, Media Distancia...) son campos distintos y se guardan tal cual."""
    rows, bad = [], 0
    for t in trains:
        if not t.get("id") or t.get("latitude") is None or t.get("longitude") is None:
            bad += 1
            continue
        d = t.get("delayMinutes")
        rows.append((t["id"], t.get("trainCode"), t.get("productName"), t.get("originName"),
                     t.get("destinationName"), t.get("nextStationName"), t.get("type"),
                     float(t["latitude"]), float(t["longitude"]),
                     int(d) if isinstance(d, (int, float)) else None))
    return rows, bad


def save(con, rows, ts=None):
    ts = ts or datetime.now(timezone.utc).isoformat(timespec="seconds")
    before = con.execute("SELECT count(*) FROM snapshots").fetchone()[0]
    con.executemany(
        "INSERT OR IGNORE INTO snapshots (ts,train_id,train_code,product,origin,destination,"
        "next_station,service_type,lat,lon,delay_minutes) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [(ts, *r) for r in rows])
    con.commit()
    return ts, con.execute("SELECT count(*) FROM snapshots").fetchone()[0] - before


def fetch_alerts(con, ts):
    """Incidencias activas de las estaciones clave. Un fallo de una estacion no corta la captura."""
    n = 0
    for code, name in config.ESTACIONES_CLAVE.items():
        try:
            obs = _get(f"/stations/{code}/alerts").get("observations", [])
        except Exception as e:  # red caida, 4xx/5xx...
            print(f"  aviso: no se pudieron leer las alertas de {name}: {e}")
            continue
        for a in obs:
            txt = a.get("text") or a.get("summary") or json.dumps(a, ensure_ascii=False)[:200]
            cur = con.execute("INSERT OR IGNORE INTO alerts (ts,station_code,alert_key,summary) "
                              "VALUES (?,?,?,?)", (ts, code, str(a.get("id") or txt[:100]), txt))
            n += cur.rowcount
    con.commit()
    return n


def run_once(con=None):
    con = con or db.connect()
    rows, bad = clean(fetch_fleet())
    ts, new = save(con, rows)
    alerts = fetch_alerts(con, ts)
    db.registrar(con, "Recolector", "Detector", "captura nueva",
                 f"{len(rows)} trenes validos, {bad} descartados, {alerts} alertas nuevas")
    print(f"[{ts}] validos={len(rows)} descartados={bad} filas_nuevas={new} alertas_nuevas={alerts}")
    return ts


if __name__ == "__main__":
    conn = db.connect()
    while True:
        try:
            run_once(conn)
        except Exception as exc:
            print(f"error en la captura: {exc}")
        if "--loop" not in sys.argv:
            break
        time.sleep(config.COLLECT_EVERY_SECONDS)
