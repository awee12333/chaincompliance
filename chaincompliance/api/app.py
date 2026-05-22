from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ..db import get_db

app = FastAPI(title="ChainCompliance API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/api/status")
def get_status():
    conn = get_db()
    reports = conn.execute("SELECT COUNT(*) as c FROM reports").fetchone()
    tokens = conn.execute("SELECT COALESCE(SUM(total_tokens),0) as t FROM token_usage").fetchone()
    return {"status": "healthy", "total_reports": reports["c"], "total_tokens": tokens["t"]}

@app.get("/api/reports")
def get_reports():
    conn = get_db()
    rows = conn.execute("SELECT * FROM reports ORDER BY timestamp DESC LIMIT 20").fetchall()
    return {"reports": [dict(r) for r in rows]}

@app.get("/api/reports/{target}")
def get_report(target: str):
    conn = get_db()
    row = conn.execute("SELECT * FROM reports WHERE target=? ORDER BY timestamp DESC LIMIT 1", (target,)).fetchone()
    if not row: return {"error": "not found"}
    return dict(row)
