from src.rag import Retriever, palabras


def test_palabras():
    assert palabras("El tren llega TARDE a la estacion") == {"tren", "llega", "tarde", "estacion"}


def test_busca_y_cita_fuente():
    r = Retriever("data/protocolos").buscar("varios trenes retrasados hacia la misma estacion", k=1)
    assert r and r[0]["fuente"] == "propagacion.md"


def test_sin_coincidencias():
    assert Retriever("data/protocolos").buscar("zzzz qqqq") == []
