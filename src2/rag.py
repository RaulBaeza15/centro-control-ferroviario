"""RAG (etapa 3). Desde la raiz: python src2/rag.py "pregunta"
Busca en los protocolos (src2/protocolos/*.md) los fragmentos mas parecidos a la pregunta."""
import glob, os, re, sys
A = os.path.dirname(os.path.abspath(__file__))
def palabras(t):
    return {w for w in re.findall(r"\w+", t.lower()) if len(w) > 3}
def cargar(verbose=True):
    chunks = []
    for f in sorted(glob.glob(os.path.join(A, "protocolos", "*.md"))):
        for p in open(f, encoding="utf-8").read().split("\n\n"):
            if p.strip():
                chunks.append((os.path.basename(f), p.strip()))
    if verbose:
        print(f"PASO 1. CARGAR: {len(chunks)} fragmentos (parrafos) de {len(set(c[0] for c in chunks))} protocolos")
        print("  por que: trozos pequenos = respuestas precisas y citables")
    return chunks
def buscar(q, chunks, k=2, verbose=True):
    qw = palabras(q)
    if verbose: print(f"PASO 2. PREGUNTA: {q!r} -> palabras clave: {sorted(qw)}")
    pts = sorted(((len(qw & palabras(c[1])), c) for c in chunks), key=lambda x: -x[0])
    res = [(s, c) for s, c in pts[:k] if s > 0]
    if verbose:
        print(f"PASO 3. PUNTUAR: puntos = palabras en comun; mejores {len(res)} fragmentos")
        for s, (f, t) in res: print(f"  [{s} pts] {f}: {t[:90]}...")
        print("  por que: es la version simple de RAG; con embeddings seria igual pero por significado")
    return res
if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "que hago si hay varios trenes retrasados hacia la misma estacion"
    res = buscar(q, cargar())
    print("PASO 4. RESPUESTA con fuentes (esto es lo que se le pasa al LLM como contexto):")
    for s, (f, t) in res: print(f"  (fuente: {f}) {t}")
