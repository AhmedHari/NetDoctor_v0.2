import os
import tempfile
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient

temp=tempfile.TemporaryDirectory()
os.environ["NETDOCTOR_DATA_DIR"]=temp.name
from app.main import app, DB, database
from app.reporting import redact
del os.environ["NETDOCTOR_DATA_DIR"]

async def local_client(scope, receive, send):
    scope=dict(scope)
    if scope["type"]=="http":
        scope["client"]=("127.0.0.1",54321)
    await app(scope,receive,send)

FIXTURE={"route":{"ip":"192.0.2.10","gateway":"192.0.2.1","interface":"test-interface"},
         "gateway_ping":{"status":"ok","loss_pct":0,"avg_ms":1},
         "internet_ping":{"status":"no_reply","loss_pct":100,"avg_ms":None,"variation_ms":None},
         "dns":{"status":"failed","host":"example.com","ms":None,"addresses":["192.0.2.10"],"error":"test-interface"},
         "tcp":{"status":"ok","host":"1.1.1.1","port":443,"ms":3,"error":None},
         "recommendations":["DNS failed while the TCP probe succeeded. Check DNS configuration or resolver availability."]}
class ApiTests(unittest.TestCase):
    def setUp(self):
        self.c=TestClient(local_client,base_url="http://127.0.0.1:8000")
        self.h={"X-NetDoctor":"1"}
        with database() as db:
            db.execute("DELETE FROM runs")
            db.execute("UPDATE settings SET retention=30,private=1")
    def run_fixture(self):
        with patch("app.main.diag.run",return_value=FIXTURE):
            r=self.c.post("/api/run",headers=self.h)
        self.assertEqual(r.status_code,200)
        return r.json()
    def test_guard(self):
        self.assertEqual(self.c.post("/api/run").status_code,403)
        self.assertEqual(self.c.post("/api/run",headers={**self.h,"Origin":"https://untrusted.invalid"}).status_code,403)
        self.assertEqual(self.c.get("/",headers={"Host":"untrusted.invalid"}).status_code,403)
        self.assertEqual(self.c.get("/",headers={"Sec-Fetch-Site":"cross-site"}).status_code,403)
        self.assertIn("frame-ancestors 'none'",self.c.get("/").headers["content-security-policy"])
    def test_history_redaction_and_exports(self):
        i=self.run_fixture()
        self.assertIsNone(i["result"]["route"]["ip"])
        self.assertNotIn("addresses",i["result"]["dns"])
        self.assertEqual(self.c.get("/api/history").json()[0]["id"],i["id"])
        r=self.c.get(f"/api/report/{i['id']}")
        self.assertNotIn("192.0.2.10",r.text)
        pdf=self.c.get(f"/api/report/{i['id']}/pdf")
        self.assertEqual(pdf.status_code,200)
        self.assertTrue(pdf.content.startswith(b"%PDF-"))
    def test_privacy_and_clear(self):
        self.c.post("/api/settings",headers=self.h,json={"retention":7,"private":False})
        i=self.run_fixture()
        self.assertEqual(i["result"]["route"]["ip"],"192.0.2.10")
        self.assertNotIn("192.0.2.10",self.c.get(f"/api/report/{i['id']}").text)
        self.c.post("/api/settings",headers=self.h,json={"retention":7,"private":True})
        with database() as db:
            self.assertNotIn("192.0.2.10",db.execute("SELECT result FROM runs").fetchone()[0])
        self.assertEqual(self.c.post("/api/history/clear",headers=self.h).status_code,200)
        self.assertEqual(self.c.get("/api/history").json(),[])
        self.assertEqual(self.c.get(f"/api/report/{i['id']}").status_code,404)
    def test_retention_and_invalid_requests(self):
        with database() as db:
            db.execute("INSERT INTO runs(created,result) VALUES (?,?)",("2000-01-01T00:00:00+00:00","{}"))
        self.assertEqual(self.c.get("/api/history").json(),[])
        self.assertEqual(self.c.post("/api/settings",headers=self.h,json={"retention":0,"private":True}).status_code,422)
        self.assertEqual(self.c.post("/api/tcp",headers=self.h,json={"host":"127.0.0.1","port":80,"authorized":False}).status_code,400)
        self.assertEqual(self.c.post("/api/tcp",headers=self.h,json={"host":"127.0.0.1","port":99999,"authorized":True}).status_code,422)
    def test_lock(self):
        from app.main import lock
        with lock:
            self.assertEqual(self.c.post("/api/run",headers=self.h).status_code,409)
            self.assertEqual(self.c.post("/api/history/clear",headers=self.h).status_code,409)
