import os
import sys

os.environ["NO_AUTO_APP"] = "1"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from src import collector, db

TRENES = [
    {"id": "ld-1", "trainCode": "1", "productName": "Alvia", "originName": "A", "destinationName": "B",
     "nextStationName": "Madrid", "type": "long_distance", "latitude": 40.0, "longitude": -3.0, "delayMinutes": 75},
    {"id": "ld-2", "trainCode": "2", "productName": "Media Distancia", "originName": "C", "destinationName": "D",
     "nextStationName": "Madrid", "type": "long_distance", "latitude": 41.0, "longitude": -3.5, "delayMinutes": 20},
    {"id": "c-3", "trainCode": "3", "productName": "Cercanias", "originName": "E", "destinationName": "F",
     "nextStationName": "Madrid", "type": "commuter", "latitude": 40.5, "longitude": -3.6, "delayMinutes": 16},
    {"id": "c-4", "trainCode": "4", "productName": "Cercanias", "originName": "G", "destinationName": "H",
     "nextStationName": "Sol", "type": "commuter", "latitude": 40.4, "longitude": -3.7, "delayMinutes": 0},
    {"id": "", "latitude": 1.0, "longitude": 1.0},          # roto: sin id
    {"id": "c-9", "latitude": None, "longitude": None},      # roto: sin posicion
]


@pytest.fixture
def con():
    c = db.connect(":memory:")
    rows, _ = collector.clean(TRENES)
    collector.save(c, rows, ts="2026-01-01T10:00:00+00:00")
    return c
