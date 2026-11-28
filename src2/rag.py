"""
RAG sencillo - Etapa 3 (referencia).

Idea: trocear los protocolos, indexarlos por palabras y, ante una pregunta,
devolver los fragmentos mas relevantes CON su fuente para que el agente cite.
Sin librerias externas: ranking por solape de palabras (version didactica;
despues se puede cambiar a embeddings sin tocar el resto).
"""
import os, re

DOCS = "data/protocolos"

def trocea(texto, fuente, tam=400):
    """Trocea un documento en fragmentos solapados por parrafos."""
    partes, buf = [], ""
    for parrafo in texto.split("\n\n"):
        if len(buf) + len(parrafo) > tam and buf:
            partes.append((buf.strip(), fuente)); buf = ""
        buf += parrafo + "\n\n"
    if buf.strip():
        partes.append((buf.strip(), fuente))
    return partes

def carga():
    frags = []
    for f in sorted(os.listdir(DOCS)):
        if f.endswith(".md"):
            frags += trocea(open(os.path.join(DOCS, f), encoding="utf-8").read(), f)
    return frags

def palabras(s):
    return set(re.findall(r"[a-záéíóúñ]{4,}", s.lower()))

def busca(pregunta, frags, k=2):
    q = palabras(pregunta)
    punt = [(len(q & palabras(t)), t, f) for t, f in frags]
    return [(t, f) for p, t, f in sorted(punt, reverse=True) if p > 0][:k]

if __name__ == "__main__":
    frags = carga()
    print(f"{len(frags)} fragmentos de {len(os.listdir(DOCS))} protocolos")
    for t, f in busca("que hago si varios trenes del mismo corredor llevan retraso", frags):
        print(f"--- fuente: {f}\n{t[:220]}\n")
