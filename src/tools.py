"""Herramientas de solo lectura que usa el agente."""
from . import db


class Herramientas:
    def __init__(self, con, rag):
        self.con, self.rag = con, rag

    def estado_red(self):
        ts = db.ultima_captura(self.con)
        if ts is None:
            return {"captura": None}
        r = self.con.execute("SELECT count(*) n, avg(delay_minutes) m, max(delay_minutes) mx "
                             "FROM snapshots WHERE ts=?", (ts,)).fetchone()
        return {"captura": ts, "trenes": r["n"], "retraso_medio": round(r["m"] or 0, 1), "retraso_max": r["mx"]}

    def trenes_retrasados(self, minimo=15, limite=5):
        ts = db.ultima_captura(self.con)
        rows = self.con.execute("SELECT train_id, product, origin, destination, delay_minutes FROM snapshots "
                                "WHERE ts=? AND delay_minutes>=? ORDER BY delay_minutes DESC LIMIT ?",
                                (ts, minimo, limite)).fetchall()
        return [dict(r) for r in rows]

    def anomalias(self, limite=5):
        ts = self.con.execute("SELECT max(ts) FROM anomalies").fetchone()[0]
        rows = self.con.execute("SELECT kind, detail, severity FROM anomalies WHERE ts=? "
                                "ORDER BY severity, id LIMIT ?", (ts, limite)).fetchall()
        return [dict(r) for r in rows]

    def buscar_protocolo(self, pregunta):
        return self.rag.buscar(pregunta)
