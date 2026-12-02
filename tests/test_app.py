from fastapi.testclient import TestClient

from src import detector
from src.app import crear_app


def test_endpoints(con):
    detector.detect(con)
    c = TestClient(crear_app(con))
    assert c.get("/api/estado").json()["trenes"] == 4
    assert len(c.get("/api/trenes").json()) == 4
    assert len(c.get("/api/trenes?solo_retrasados=true").json()) == 3
    assert len(c.get("/api/anomalias").json()) == 2
    r = c.post("/api/pregunta", json={"pregunta": "retrasos en la red"}).json()
    assert "respuesta" in r
    m = c.get("/api/metricas").json()
    assert m["sistema"]["peticiones"] >= 5 and m["agente"]["consultas"] == 1
    assert "app_requests_total" in c.get("/metrics").text
    assert c.get("/").status_code == 200


def test_agentes_y_respuesta_amable(con):
    detector.detect(con)
    c = TestClient(crear_app(con))
    r = c.post("/api/pregunta", json={"pregunta": "como consigo que me quiera la chica que me gusta?"}).json()
    assert r["bloqueada"] and "preguntame" in r["respuesta"] and r["traza"]
    a = c.get("/api/agentes").json()
    assert len(a["agentes"]) == 5 and any(m["origen"] == "Detector" for m in a["mensajes"])
