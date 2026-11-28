"""RAG: recupera fragmentos de los protocolos (data/protocolos/*.md) para fundamentar respuestas.
Puntuacion por solapamiento de palabras ponderado por rareza (TF-IDF simplificado).
Cada fragmento conserva su fuente para poder citarla."""
import glob
import math
import os
import re

from . import config


def palabras(texto):
    return {w for w in re.findall(r"\w+", texto.lower()) if len(w) > 3}


class Retriever:
    def __init__(self, carpeta=None):
        carpeta = carpeta or config.PROTOCOLOS_DIR
        self.chunks = []
        for f in sorted(glob.glob(os.path.join(carpeta, "*.md"))):
            if os.path.basename(f).upper().startswith("LEEME"):
                continue
            for p in open(f, encoding="utf-8").read().split("\n\n"):
                p = p.strip()
                if p and not p.startswith("#"):
                    self.chunks.append((os.path.basename(f), p))
        n = max(len(self.chunks), 1)
        df = {}
        for _, t in self.chunks:
            for w in palabras(t):
                df[w] = df.get(w, 0) + 1
        self.idf = {w: math.log(1 + n / c) for w, c in df.items()}

    def buscar(self, pregunta, k=2):
        """Devuelve [{'fuente','texto','puntos'}] de mayor a menor relevancia (solo puntos > 0)."""
        q = palabras(pregunta)
        res = []
        for fuente, texto in self.chunks:
            s = sum(self.idf.get(w, 0) for w in q & palabras(texto))
            if s > 0:
                res.append({"fuente": fuente, "texto": texto, "puntos": round(s, 2)})
        return sorted(res, key=lambda r: -r["puntos"])[:k]
