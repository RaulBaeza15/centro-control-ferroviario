"""App web (etapa 4). Desde la raiz: python src2/app.py  y abrir http://127.0.0.1:8000
Necesita: pip install fastapi uvicorn. Antes: collector y detector."""
import os, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rag
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "red.db")
CHUNKS = rag.cargar()
app = FastAPI(title="Centro de control ferroviario")
def q(sql, args=()):
    con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
    rows = [dict(r) for r in con.execute(sql, args)]; con.close(); return rows
@app.get("/api/estado")
def estado():
    r = q("SELECT count(*) n, round(avg(delay_minutes),1) media, max(ts) ts FROM snapshots "
          "WHERE ts=(SELECT max(ts) FROM snapshots)")[0]
    print(f"[/api/estado] {r}"); return r
@app.get("/api/trenes")
def trenes(solo_retrasados: bool = False):
    sql = "SELECT train_id, product, origin, destination, delay_minutes FROM snapshots WHERE ts=(SELECT max(ts) FROM snapshots)"
    if solo_retrasados: sql += " AND delay_minutes>=15"
    r = q(sql + " ORDER BY delay_minutes DESC LIMIT 100")
    print(f"[/api/trenes] devuelvo {len(r)} trenes"); return r
@app.get("/api/anomalias")
def anomalias():
    r = q("SELECT kind, detail, severity FROM anomalies WHERE ts=(SELECT max(ts) FROM anomalies)")
    print(f"[/api/anomalias] devuelvo {len(r)} anomalias (las guardo el detector)"); return r
@app.post("/api/pregunta")
def pregunta(d: dict):
    txt = d.get("pregunta", "")
    print(f"[/api/pregunta] pregunta: {txt!r}")
    frag = rag.buscar(txt, CHUNKS)
    return {"pregunta": txt, "protocolos": [{"fuente": f, "texto": t} for _, (f, t) in frag],
            "anomalias_actuales": anomalias()[:5]}
@app.get("/", response_class=HTMLResponse)
def home():
    return """<h1>Centro de control ferroviario</h1><h3>Estado</h3><pre id=e></pre>
<h3>Anomalias</h3><pre id=a></pre><h3>Pregunta al protocolo</h3>
<input id=p size=60 value="que hago si hay trenes retrasados hacia la misma estacion"><button onclick=ask()>Preguntar</button><pre id=r></pre>
<script>
fetch('/api/estado').then(r=>r.json()).then(j=>e.textContent=JSON.stringify(j,null,1));
fetch('/api/anomalias').then(r=>r.json()).then(j=>a.textContent=j.map(x=>'['+x.severity+'] '+x.detail).join('\\n'));
function ask(){fetch('/api/pregunta',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({pregunta:p.value})})
.then(r=>r.json()).then(j=>r.textContent=j.protocolos.map(x=>'('+x.fuente+') '+x.texto).join('\\n\\n'))}
</script>"""
if __name__ == "__main__":
    import uvicorn
    print("Arrancando en http://127.0.0.1:8000 (Ctrl+C para parar). Docs automaticas: /docs")
    uvicorn.run(app, host="127.0.0.1", port=8000)
