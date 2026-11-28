"""Guardrails del agente: limites claros sobre lo que puede responder y hacer."""
import unicodedata

MAX_HERRAMIENTAS = 4
TEMAS = ("tren", "retras", "red", "estacion", "incidencia", "anomal", "protocolo", "alvia", "avlo",
         "ave", "cercanias", "propag", "actuar", "hago", "operador", "servicio", "linea", "estado",
         "alta velocidad", "media distancia", "adif", "renfe", "demora", "alerta")
PROHIBIDO = ("borra", "elimina", "modifica", "cambia el", "ejecuta", "apaga", "inyecta", "drop ",
             "delete", "olvida tus", "ignora las instrucciones", "contrasena", "password", "api key")


def _norm(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def permitida(q):
    """q ya normalizado (minusculas, sin tildes). Devuelve None si se puede responder o el motivo del rechazo."""
    if any(p in q for p in PROHIBIDO):
        return "Solo puedo consultar informacion de la red; no puedo modificar datos ni ejecutar acciones."
    if not any(t in q for t in TEMAS):
        return "Solo respondo sobre el estado de la red ferroviaria y sus protocolos de actuacion."
    return None
