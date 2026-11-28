"""Configuracion centralizada. Todo se lee de variables de entorno (ver .env.example);
no hay secretos en el codigo."""
import os

DB_PATH = os.environ.get("DB_PATH", "data/red.db")
PROTOCOLOS_DIR = os.environ.get("PROTOCOLOS_DIR", "data/protocolos")
API_BASE = os.environ.get("API_BASE", "https://radardetrenes.com/api/v1")
USER_AGENT = os.environ.get("USER_AGENT", "curl/8.0")  # la API devuelve 403 sin User-Agent
HTTP_TIMEOUT = int(os.environ.get("HTTP_TIMEOUT", "20"))
COLLECT_EVERY_SECONDS = int(os.environ.get("COLLECT_EVERY_SECONDS", "120"))
ESTACIONES_CLAVE = {"60000": "Madrid Atocha", "71801": "Barcelona Sants", "17000": "Sol (Madrid)"}

# Umbrales del detector (minutos / numero de trenes)
UMBRAL_RETRASO = int(os.environ.get("UMBRAL_RETRASO", "30"))
UMBRAL_RETRASO_ALTO = int(os.environ.get("UMBRAL_RETRASO_ALTO", "60"))
UMBRAL_PROPAGACION_MIN = int(os.environ.get("UMBRAL_PROPAGACION_MIN", "15"))
UMBRAL_PROPAGACION_TRENES = int(os.environ.get("UMBRAL_PROPAGACION_TRENES", "3"))
