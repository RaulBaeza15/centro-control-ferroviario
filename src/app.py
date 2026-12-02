"""API y panel web. Uso:  uvicorn src.app:app --reload   (o python -m src.app)"""
import os
import time

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import config, db
from .agent import Agente
from .metrics import Metrics

WEB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web")


class Pregunta(BaseModel):
    pregunta: str


def crear_app(con=None):
    con = con or db.connect()
    agente, metricas = Agente(con), Metrics()
    app = FastAPI(title="Centro de control ferroviario")

    @app.middleware("http")
    async def medir(request: Request, call_next):
        t0 = time.time()
        try:
            resp = await call_next(request)
            estado = resp.status_code
        except Exception:
            metricas.registrar(request.method, request.url.path, 500, time.time() - t0)
            raise
        metricas.registrar(request.method, request.url.path, estado, time.time() - t0)
        return resp

    @app.get("/api/estado")
    def estado():
        return metricas.datos_red(con)

    @app.get("/api/trenes")
    def trenes(solo_retrasados: bool = False, limite: int = 400):
        ts = db.ultima_captura(con)
        sql = ("SELECT train_id, product, service_type, origin, destination, lat, lon, delay_minutes "
               "FROM snapshots WHERE ts=?")
        if solo_retrasados:
            sql += " AND delay_minutes>=15"
        return [dict(r) for r in con.execute(sql + " ORDER BY delay_minutes DESC LIMIT ?", (ts, min(limite, 1000)))]

    @app.get("/api/anomalias")
    def anomalias():
        ts = con.execute("SELECT max(ts) FROM anomalies").fetchone()[0]
        return [dict(r) for r in con.execute("SELECT kind, detail, severity FROM anomalies WHERE ts=? "
                                             "ORDER BY severity, id", (ts,))]

    @app.post("/api/pregunta")
    def pregunta(p: Pregunta):
        res = agente.preguntar(p.pregunta[:500])
        metricas.registrar_agente(res["bloqueada"], len(res["herramientas"]), res["segundos"])
        return res

    @app.get("/api/agentes")
    def agentes():
        """Que agentes hay, que hizo cada uno por ultima vez y el registro de mensajes entre ellos."""
        info = {"Recolector": "Descarga y limpia los trenes de la API",
                "Detector": "Aplica 3 reglas y calcula anomalias",
                "Guardian": "Aplica los guardrails a cada pregunta",
                "Documentalista (RAG)": "Busca en los protocolos y cita la fuente",
                "Agente de consulta": "Atiende preguntas usando herramientas de solo lectura"}
        ult = {}
        for r in con.execute("SELECT ts, origen, destino, accion, detalle FROM agent_log ORDER BY id"):
            for n in (r["origen"], r["destino"]):
                ult[n] = dict(r)  # ultima actividad de cada agente (como emisor o receptor)
        lista = [{"nombre": n, "funcion": f, "ultima_accion": ult.get(n)} for n, f in info.items()]
        log = [dict(r) for r in con.execute("SELECT ts, origen, destino, accion, detalle FROM agent_log "
                                            "ORDER BY id DESC LIMIT 30")]
        return {"agentes": lista, "mensajes": log}

    @app.get("/api/metricas")
    def api_metricas():
        return metricas.resumen(con)

    @app.get("/metrics", response_class=PlainTextResponse)
    def prom():
        return metricas.prometheus(con)

    @app.get("/")
    def home():
        return FileResponse(os.path.join(WEB, "index.html"))

    if os.path.isdir(WEB):
        app.mount("/web", StaticFiles(directory=WEB), name="web")
    return app


app = crear_app() if os.environ.get("NO_AUTO_APP") != "1" else None

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.app:app", host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "8000")))
