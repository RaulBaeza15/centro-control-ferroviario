"""Agente de consulta del centro de control.
Razona sobre la red usando HERRAMIENTAS de solo lectura y cita siempre sus fuentes.
Guardrails: (1) solo temas de la red ferroviaria, (2) solo lectura: se rechaza cualquier
orden de modificar/borrar/ejecutar, (3) maximo de llamadas a herramientas, (4) sin datos
no se inventa: se dice que no hay informacion, (5) los protocolos se citan con su fuente.
El 'cerebro' es un enrutador por intenciones; las herramientas son las mismas que usaria
un modelo de lenguaje, asi que se puede sustituir el enrutador por un LLM sin tocar el resto."""
import re
import time

from . import db
from .guardrails import MAX_HERRAMIENTAS, _norm, permitida
from .rag import Retriever
from .tools import Herramientas


class Agente:
    def __init__(self, con, retriever=None):
        self.con = con
        self.rag = retriever or Retriever()
        h = Herramientas(con, self.rag)
        self.herramientas = {"estado_red": h.estado_red, "trenes_retrasados": h.trenes_retrasados,
                             "anomalias": h.anomalias, "buscar_protocolo": h.buscar_protocolo}

    # ---- guardrails + razonamiento ----
    def preguntar(self, pregunta):
        t0 = time.time()
        q = _norm(pregunta)
        traza = []  # mensajes entre agentes para esta consulta (se muestran en el panel)

        def anotar(destino, accion, detalle=""):
            traza.append(db.registrar(self.con, "Agente de consulta", destino, accion, detalle))

        motivo = permitida(q)
        anotar("Guardian", "revisa la pregunta", "rechazada: fuera de tema o no es de solo lectura" if motivo
               else "permitida")
        if motivo:
            return {"respuesta": motivo, "fuentes": [], "herramientas": [], "bloqueada": True,
                    "segundos": time.time() - t0, "traza": traza}
        usadas, partes, fuentes, an = [], [], [], []

        def usar(nombre, *a, **k):
            if len(usadas) >= MAX_HERRAMIENTAS:
                return None
            usadas.append(nombre)
            res = self.herramientas[nombre](*a, **k)
            destino = "Documentalista (RAG)" if nombre == "buscar_protocolo" else "Herramienta " + nombre
            anotar(destino, "consulta (solo lectura)", f"{len(res) if isinstance(res, list) else 'ok'} resultado(s)")
            return res

        if re.search(r"retras|demora|tarde", q) or "estado" in q or "red" in q.split():
            e = usar("estado_red")
            if e and e.get("captura"):
                partes.append(f"Ahora circulan {e['trenes']} trenes con un retraso medio de {e['retraso_medio']} min "
                              f"(maximo {e['retraso_max']} min). Captura: {e['captura']}.")
                for t in usar("trenes_retrasados"):
                    partes.append(f"- {t['product']} {t['origin']} -> {t['destination']}: {t['delay_minutes']} min "
                                  f"(tren {t['train_id']})")
                fuentes.append("datos: tabla snapshots")
            else:
                partes.append("No hay datos de la red todavia: ejecuta el collector.")
        if re.search(r"anomal|incidencia|alerta|propag", q):
            an = usar("anomalias") or []
            if an:
                partes.append("Anomalias detectadas:")
                partes += [f"- [{a['severity']}] {a['detail']}" for a in an]
                fuentes.append("datos: tabla anomalies")
            else:
                partes.append("No hay anomalias registradas en la ultima captura.")
        if re.search(r"protocolo|actu|hago|hacer|procedimiento|criterio|propag|incidencia|retras", q):
            consulta = pregunta
            if "anomalias" in usadas:
                consulta += " " + " ".join(sorted({a["kind"] for a in an}))
            for r in usar("buscar_protocolo", consulta) or []:
                partes.append(f"Segun el protocolo ({r['fuente']}): {r['texto']}")
                fuentes.append(r["fuente"])
        if not partes:
            partes.append("No tengo informacion suficiente para responder a eso con los datos y protocolos disponibles.")
        return {"respuesta": "\n".join(partes), "fuentes": sorted(set(fuentes)), "herramientas": usadas,
                "bloqueada": False, "segundos": time.time() - t0, "traza": traza}
