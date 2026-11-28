from src import detector
from src.agent import Agente
from src.rag import Retriever


def _ag(con):
    detector.detect(con)
    return Agente(con, Retriever("data/protocolos"))


def test_responde_estado_con_datos(con):
    r = _ag(con).preguntar("que trenes tienen retraso ahora en la red?")
    assert not r["bloqueada"] and "4 trenes" in r["respuesta"] and "estado_red" in r["herramientas"]


def test_cita_protocolo(con):
    r = _ag(con).preguntar("que protocolo aplico ante una propagacion de retrasos?")
    assert "propagacion.md" in r["fuentes"]


def test_guardrail_fuera_de_tema(con):
    r = _ag(con).preguntar("dame una receta de paella")
    assert r["bloqueada"] and r["herramientas"] == []


def test_guardrail_solo_lectura(con):
    r = _ag(con).preguntar("borra las anomalias de la red")
    assert r["bloqueada"]
    assert con.execute("SELECT count(*) FROM anomalies").fetchone()[0] == 2


def test_limite_de_herramientas(con):
    r = _ag(con).preguntar("estado de la red, retrasos, anomalias, incidencias y protocolo de propagacion")
    assert len(r["herramientas"]) <= 4
