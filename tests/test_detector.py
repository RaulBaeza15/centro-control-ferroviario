from src import detector


def test_retraso_anomalo_y_gravedad(con):
    res = detector.retrasos_anomalos(con, "2026-01-01T10:00:00+00:00")
    assert len(res) == 1 and res[0][2] == "alta" and "ld-1" in res[0][1]


def test_propagacion(con):
    res = detector.propagaciones(con, "2026-01-01T10:00:00+00:00")
    assert len(res) == 1 and "Madrid" in res[0][1] and "3 trenes" in res[0][1]


def test_detect_guarda_sin_duplicar(con):
    n1 = len(detector.detect(con))
    detector.detect(con)
    assert con.execute("SELECT count(*) FROM anomalies").fetchone()[0] == n1 == 2
