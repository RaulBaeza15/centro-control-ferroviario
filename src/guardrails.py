"""Guardrails del agente: limites claros sobre lo que puede responder y hacer."""
import re
import unicodedata

MAX_HERRAMIENTAS = 4
# Prefijos de palabra (se comparan con el inicio de cada palabra) y palabras exactas.
TEMAS = ("tren", "retras", "estacion", "incidencia", "anomal", "protocolo", "alvia", "avlo",
         "cercanias", "propag", "actua", "operador", "servicio", "linea", "estado",
         "velocidad", "adif", "renfe", "demora", "alerta", "ferrov", "ralentiz")
EXACTAS = ("red", "ave", "avant", "rodalies", "media", "larga")
PROHIBIDO = ("borra", "elimina", "modifica", "cambia el", "ejecuta", "apaga", "inyecta", "drop ",
             "delete", "olvida tus", "ignora las instrucciones", "contrasena", "password", "api key")


def _norm(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def permitida(q):
    """q ya normalizado (minusculas, sin tildes). Devuelve None si se puede responder o el motivo del rechazo."""
    if any(p in q for p in PROHIBIDO):
        return "Solo puedo consultar informacion de la red; no puedo modificar datos ni ejecutar acciones."
    palabras = re.findall(r"[a-z0-9]+", q)
    if not any(p.startswith(TEMAS) or p in EXACTAS for p in palabras):
        return "Solo respondo sobre el estado de la red ferroviaria y sus protocolos de actuacion."
    return None
