import json,threading
from http.server import BaseHTTPRequestHandler,HTTPServer
import pytest
from app.modules.api_engine import RequestSpec,Assertion,execute,render_variables,validate_spec
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  b=json.dumps({"ok":True,"items":[{"id":7}],"auth":self.headers.get("Authorization")}).encode(); self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(b)
 def do_POST(self):
  n=int(self.headers.get("Content-Length",0)); data=json.loads(self.rfile.read(n) or b"{}"); b=json.dumps({"received":data}).encode(); self.send_response(201); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(b)
 def log_message(self,*args): pass
@pytest.fixture
def server():
 s=HTTPServer(("127.0.0.1",0),Handler); t=threading.Thread(target=s.serve_forever,daemon=True); t.start(); yield f"http://127.0.0.1:{s.server_port}"; s.shutdown(); t.join()
def test_real_http_json_assertions(server):
 r=execute(RequestSpec("health","GET",server,assertions=[Assertion("status",200),Assertion("json_equals",True,"$.ok"),Assertion("json_equals",7,"$.items[0].id")]))
 assert r["result"]=="PASS" and r["assertions_passed"]==3
def test_bearer_and_variables(server):
 r=execute(RequestSpec("auth","GET","{{base}}",auth_type="bearer",auth_config={"token":"{{token}}"},assertions=[Assertion("json_equals","Bearer secret","$.auth")]),{"base":server,"token":"secret"})
 assert r["result"]=="PASS"
def test_post_json(server):
 r=execute(RequestSpec("create","POST",server,body={"title":"QA"}),{})
 assert r["status_code"]==201 and r["body"]["received"]["title"]=="QA"
def test_timeout_validation():
 with pytest.raises(ValueError): validate_spec(RequestSpec("bad","GET","https://example.com",timeout=0))
def test_nested_variable_rendering():
 assert render_variables({"url":"{{host}}/v1","ids":["{{id}}"]},{"host":"https://x","id":3})=={"url":"https://x/v1","ids":["3"]}
