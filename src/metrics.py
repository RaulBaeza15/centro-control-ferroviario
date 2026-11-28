"""Metricas del propio sistema (peticiones, latencias, errores, uso del agente)
y del dato de la red (frescura, trenes, retraso medio). Formato JSON y Prometheus."""
import threading
import time
from collections import defaultdict
from datetime import datetime, timezone

from . import db


class Metrics:
    def __init__(self):
        self._lock = threading.Lock()
        self.arranque = time.time()
        self.peticiones = defaultdict(int)   # (metodo, ruta, estado) -> n
        self.latencias = defaultdict(list)   # ruta -> [segundos]
        self.errores = 0
        self.agente = defaultdict(int)       # consultas, bloqueadas, herramientas
        self.agente_latencias = []

    def registrar(self, metodo, ruta, estado, segundos):
        with self._lock:
            self.peticiones[(metodo, ruta, estado)] += 1
            self.latencias[ruta].append(segundos)
            if estado >= 500:
                self.errores += 1

    def registrar_agente(self, bloqueada, herramientas, segundos):
        with self._lock:
            self.agente["consultas"] += 1
            self.agente["bloqueadas"] += int(bloqueada)
            self.agente["llamadas_herramientas"] += herramientas
            self.agente_latencias.append(segundos)

    @staticmethod
    def _p95(xs):
        if not xs:
            return 0.0
        xs = sorted(xs)
        return round(xs[min(len(xs) - 1, int(len(xs) * 0.95))] * 1000, 2)

    def datos_red(self, con):
        ts = db.ultima_captura(con)
        if ts is None:
            return {"captura": None, "trenes": 0, "retraso_medio": None, "segundos_desde_captura": None}
        r = con.execute("SELECT count(*) n, avg(delay_minutes) m FROM snapshots WHERE ts=?", (ts,)).fetchone()
        edad = (datetime.now(timezone.utc) - datetime.fromisoformat(ts)).total_seconds()
        return {"captura": ts, "trenes": r["n"], "retraso_medio": round(r["m"] or 0, 2),
                "segundos_desde_captura": int(edad)}

    def resumen(self, con):
        with self._lock:
            total = sum(self.peticiones.values())
            por_ruta = {ruta: {"n": len(v), "p95_ms": self._p95(v),
                               "media_ms": round(sum(v) / len(v) * 1000, 2)}
                        for ruta, v in self.latencias.items()}
            return {"sistema": {"uptime_s": int(time.time() - self.arranque), "peticiones": total,
                                "errores_5xx": self.errores, "por_ruta": por_ruta},
                    "agente": {**self.agente, "p95_ms": self._p95(self.agente_latencias)},
                    "red": self.datos_red(con)}

    def prometheus(self, con):
        r = self.resumen(con)
        lineas = [f"app_requests_total {r['sistema']['peticiones']}",
                  f"app_errors_total {r['sistema']['errores_5xx']}",
                  f"agent_queries_total {r['agente'].get('consultas', 0)}",
                  f"agent_blocked_total {r['agente'].get('bloqueadas', 0)}",
                  f"network_trains {r['red']['trenes']}",
                  f"network_mean_delay_minutes {r['red']['retraso_medio'] or 0}"]
        for ruta, v in r["sistema"]["por_ruta"].items():
            lineas.append(f'app_latency_p95_ms{{route="{ruta}"}} {v["p95_ms"]}')
        return "\n".join(lineas) + "\n"
