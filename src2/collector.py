"""
Recolector de datos ferroviarios - Etapa 1 de la PEC.

Que hace:
  1. Pide a la API de RadarDeTrenes la flota en circulacion, los avisos de
     las estaciones principales y el catalogo de estaciones.
  2. Limpia: quita duplicados, normaliza tipos y descarta registros rotos.
  3. Guarda en SQLite (un unico archivo, data/red.db).

Entradas:  respuestas JSON de la API (https://radardetrenes.com/api/v1).
Salidas:   filas en las tablas snapshots, alerts y stations de red.db.
"""
import json
import sqlite3
import time
import urllib.request
from datetime import datetime, timezone

BASE = "https://radardetrenes.com/api/v1"
DB = "data/red.db"

# Estaciones grandes cuyas incidencias nos interesan vigilar
ESTACIONES_CLAVE = ["60000", "71801", "17000"]  # Atocha, Sants, Sol


def get_json(path):
    """Pide un endpoint y devuelve el JSON ya parseado."""
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "curl/8.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def init_db(conn):
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts TEXT NOT NULL,              -- momento de la captura (UTC)
        train_id TEXT NOT NULL,        -- id del tren, p.ej. ld-05173
        train_code TEXT,               -- numero comercial, p.ej. 05173
        product TEXT,                  -- AVE, Avlo, Media Distancia...
        origin TEXT, destination TEXT,
        next_station TEXT,
        lat REAL, lon REAL,
        delay_minutes INTEGER,
        UNIQUE(ts, train_id)           -- limpieza: mismo tren no se repite en la misma captura
    );
    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts TEXT NOT NULL,
        station_code TEXT NOT NULL,
        alert_key TEXT NOT NULL,       -- huella de la incidencia para no duplicarla
        summary TEXT,
        UNIQUE(station_code, alert_key)
    );
    CREATE TABLE IF NOT EXISTS stations (
        code TEXT PRIMARY KEY,
        name TEXT, lat REAL, lon REAL, type TEXT
    );
    """)


def limpio(t):
    """Valida y normaliza un tren; devuelve None si el registro esta roto."""
    if not t.get("id") or t.get("latitude") is None:
        return None
    delay = t.get("delayMinutes")
    return (
        t["id"], t.get("trainCode"), t.get("productName"),
        t.get("originName"), t.get("destinationName"), t.get("nextStationName"),
        float(t["latitude"]), float(t["longitude"]),
        int(delay) if isinstance(delay, (int, float)) else None,
    )


def captura(conn):
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    flota = get_json("/fleet?type=all").get("trains", [])
    filas = [f for f in (limpio(t) for t in flota) if f]
    conn.executemany(
        "INSERT OR IGNORE INTO snapshots "
        "(ts, train_id, train_code, product, origin, destination, next_station, lat, lon, delay_minutes) "
        "VALUES (?,?,?,?,?,?,?,?,?,?)",
        [(ts, *f) for f in filas],
    )
    n_alertas = 0
    for code in ESTACIONES_CLAVE:
        for a in get_json(f"/stations/{code}/alerts").get("observations", []):
            key = a.get("id") or json.dumps(a, sort_keys=True)[:120]
            cur = conn.execute(
                "INSERT OR IGNORE INTO alerts (ts, station_code, alert_key, summary) VALUES (?,?,?,?)",
                (ts, code, key, a.get("text") or a.get("summary") or key),
            )
            n_alertas += cur.rowcount
    conn.commit()
    return len(flota), len(filas), n_alertas


def carga_estaciones(conn):
    for tipo in ("ld", "commuter"):
        for s in get_json(f"/stations?type={tipo}").get("stations", []):
            conn.execute(
                "INSERT OR REPLACE INTO stations (code, name, lat, lon, type) VALUES (?,?,?,?,?)",
                (str(s["code"]), s.get("name"), s.get("latitude"), s.get("longitude"), tipo),
            )
    conn.commit()


if __name__ == "__main__":
    conn = sqlite3.connect(DB)
    init_db(conn)
    carga_estaciones(conn)
    crudos, buenos, alertas = captura(conn)
    print(f"[{datetime.now():%H:%M:%S}] trenes recibidos={crudos} guardados={buenos} alertas_nuevas={alertas}")
    conn.close()
