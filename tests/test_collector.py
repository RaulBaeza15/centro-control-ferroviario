from src import collector
from tests.conftest import TRENES


def test_clean_descarta_rotos():
    rows, bad = collector.clean(TRENES)
    assert len(rows) == 4 and bad == 2


def test_clean_respeta_tipo_y_producto():
    rows, _ = collector.clean(TRENES)
    ld2 = [r for r in rows if r[0] == "ld-2"][0]
    assert ld2[2] == "Media Distancia" and ld2[6] == "long_distance"


def test_save_no_duplica(con):
    rows, _ = collector.clean(TRENES)
    _, nuevas = collector.save(con, rows, ts="2026-01-01T10:00:00+00:00")
    assert nuevas == 0
