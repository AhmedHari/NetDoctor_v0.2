"""Local-only API. Single-process, single-user service."""
import json
import os
import re
import sqlite3
import threading
from datetime import datetime, timezone, timedelta
from pathlib import Path
from contextlib import contextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from app import diagnostics as diag
from app.reporting import redact, pdf_report

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("NETDOCTOR_DATA_DIR", str(Path.home() / "Library" / "Application Support" / "NetDoctor")))
DB = DATA / "history.sqlite3"
DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
DATA.chmod(0o700)

@contextmanager
def database():
    db = sqlite3.connect(DB, timeout=5)
    try:
        with db:
            yield db
    finally:
        db.close()
        DB.chmod(0o600)

with database() as db:
    db.execute("CREATE TABLE IF NOT EXISTS runs (id INTEGER PRIMARY KEY, created TEXT NOT NULL, result TEXT NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS settings (id INTEGER PRIMARY KEY CHECK(id=1), retention INTEGER NOT NULL, private INTEGER NOT NULL)")
    db.execute("INSERT OR IGNORE INTO settings VALUES (1,30,1)")

app = FastAPI(title="NetDoctor", version="0.2.0", docs_url=None, redoc_url=None, openapi_url=None)
lock = threading.Lock()
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

@app.middleware("http")
async def guard(request: Request, call_next):
    host = request.headers.get("host","")
    if not re.fullmatch(r"(?:127\.0\.0\.1|localhost)(?::\d{1,5})?",host):
        return JSONResponse({"error":"Loopback host required"},403)
    if request.client and request.client.host not in ("127.0.0.1","::1"):
        return JSONResponse({"error":"Loopback client required"},403)
    origin = request.headers.get("origin")
    if origin and origin != "http://"+host:
        return JSONResponse({"error":"Cross-origin request rejected"},403)
    if request.headers.get("sec-fetch-site") == "cross-site":
        return JSONResponse({"error":"Cross-site request rejected"},403)
    if request.method not in ("GET","HEAD") and request.headers.get("x-netdoctor") != "1":
        return JSONResponse({"error":"Request rejected"},403)
    response = await call_next(request)
    response.headers.update({"Cache-Control":"no-store","X-Content-Type-Options":"nosniff","X-Frame-Options":"DENY","Referrer-Policy":"no-referrer","Content-Security-Policy":"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"})
    return response

def settings(db):
    days, private = db.execute("SELECT retention,private FROM settings WHERE id=1").fetchone()
    return {"retention":days,"private":bool(private)}

def prune(db):
    cutoff=(datetime.now(timezone.utc)-timedelta(days=settings(db)["retention"])).isoformat()
    db.execute("DELETE FROM runs WHERE created < ?",(cutoff,))

@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")

@app.post("/api/run")
def run():
    if not lock.acquire(blocking=False):
        raise HTTPException(409,"A diagnostic is already running")
    try:
        result = diag.run()
        created = datetime.now(timezone.utc).isoformat()
        with database() as db:
            prune(db)
            if settings(db)["private"]:
                result=redact(result)
            cursor=db.execute("INSERT INTO runs(created,result) VALUES (?,?)",(created,json.dumps(result)))
            return {"id":cursor.lastrowid,"created":created,"result":result}
    finally:
        lock.release()

@app.get("/api/history")
def history():
    with database() as db:
        prune(db)
        rows=db.execute("SELECT id,created,result FROM runs ORDER BY id DESC LIMIT 50").fetchall()
        private=settings(db)["private"]
    return [{"id":i,"created":c,"result":redact(json.loads(r)) if private else json.loads(r)} for i,c,r in rows]

@app.get("/api/settings")
def get_settings():
    with database() as db:
        return settings(db)

class Settings(BaseModel):
    retention:int=Field(ge=1,le=365)
    private:bool

@app.post("/api/settings")
def save_settings(payload:Settings):
    with database() as db:
        db.execute("UPDATE settings SET retention=?, private=? WHERE id=1",(payload.retention,int(payload.private)))
        prune(db)
        if payload.private:
            for i,r in db.execute("SELECT id,result FROM runs").fetchall():
                db.execute("UPDATE runs SET result=? WHERE id=?",(json.dumps(redact(json.loads(r))),i))
        return settings(db)

@app.post("/api/history/clear")
def clear():
    if not lock.acquire(blocking=False):
        raise HTTPException(409,"Wait until the diagnostic finishes")
    try:
        with database() as db:
            db.execute("DELETE FROM runs")
        return {"cleared":True}
    finally:
        lock.release()

def get_run(run_id):
    with database() as db:
        prune(db)
        row=db.execute("SELECT created,result FROM runs WHERE id=?",(run_id,)).fetchone()
    if row is None:
        raise HTTPException(404,"Run not found")
    return {"id":run_id,"created":row[0],"result":redact(json.loads(row[1]))}

@app.get("/api/report/{run_id}")
def report(run_id:int):
    return Response(json.dumps(get_run(run_id),indent=2),media_type="application/json",headers={"Content-Disposition":f'attachment; filename="netdoctor-run-{run_id}.json"'})

@app.get("/api/report/{run_id}/pdf")
def report_pdf(run_id:int):
    return Response(pdf_report(get_run(run_id)),media_type="application/pdf",headers={"Content-Disposition":f'attachment; filename="netdoctor-run-{run_id}.pdf"'})

class PortRequest(BaseModel):
    host:str=Field(min_length=1,max_length=253)
    port:int=Field(ge=1,le=65535)
    authorized:bool

@app.post("/api/tcp")
def port_test(payload:PortRequest):
    if not payload.authorized or not re.fullmatch(r"[A-Za-z0-9.:-]+",payload.host):
        raise HTTPException(400,"Provide an authorized host name or IP address")
    return diag.tcp(payload.host,payload.port)

@app.post("/api/neighbors")
def neighbors():
    return diag.neighbors()
