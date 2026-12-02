"""Acceso a SQLite: conexion y esquema."""
import os
import sqlite3
from datetime import datetime, timezone

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    train_id TEXT NOT NULL,
    train_code TEXT, product TEXT, origin TEXT, destination TEXT, next_station TEXT,
    service_type TEXT,
    lat REAL, lon REAL, delay_minutes INTEGER,
    UNIQUE(ts, train_id)
);
CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT,
    station_code TEXT, alert_key TEXT, summary TEXT,
    UNIQUE(station_code, alert_key)
);
CREATE TABLE IF NOT EXISTS anomalies (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, kind TEXT, detail TEXT, severity TEXT,
    UNIQUE(ts, kind, detail)
);
CREATE TABLE IF NOT EXISTS agent_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, origen TEXT, destino TEXT, accion TEXT, detalle TEXT
);
"""


def connect(path=None):
    path = path or config.DB_PATH
    if path != ":memory:":
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    con = sqlite3.connect(path, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def registrar(con, origen, destino, accion, detalle=""):
    """Anota un mensaje entre agentes (quien avisa a quien, que hace y con que resultado)."""
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    con.execute("INSERT INTO agent_log (ts,origen,destino,accion,detalle) VALUES (?,?,?,?,?)",
                (ts, origen, destino, accion, str(detalle)[:300]))
    con.commit()
    return {"origen": origen, "destino": destino, "accion": accion, "detalle": str(detalle)[:300]}


def ultima_captura(con):
    return con.execute("SELECT max(ts) FROM snapshots").fetchone()[0]
