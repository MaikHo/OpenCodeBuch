#!/usr/bin/env python3
"""Prüft native primäre Commands von OpenCode 2.4.4 mit einem Loopback-Testanbieter.

Der Testanbieter liefert eine feste Antwort und ruft keine Werkzeuge auf.
Geprüft sind Registrierung und Ausführung der Commands, Rollenwahl und
Argumentersetzung, nicht Semantik, Freigaben oder Modellverhalten.
Es wird kein externes Konto verwendet.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse
import base64, json, os, pathlib, secrets, shutil, socket, subprocess, tempfile, threading, time, urllib.error, urllib.request
T = pathlib.Path(__file__).resolve().parents[1] / "Template"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--opencode", required=True, help="Pfad oder Name der CLI 2.4.4")
args = parser.parse_args()
B = str(pathlib.Path(shutil.which(args.opencode) or args.opencode).resolve())
class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *_): pass
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(data)
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        for delta, reason in (({"role":"assistant","content":"COMMAND_FIXTURE_OK"},None),({}, "stop")):
            chunk = {"id":"fixture","object":"chat.completion.chunk","created":1,"model":"demo","choices":[{"index":0,"delta":delta,"finish_reason":reason}]}
            self.wfile.write(("data: "+json.dumps(chunk)+"\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")
with tempfile.TemporaryDirectory() as td, ThreadingHTTPServer(("127.0.0.1",0), Fixture) as llm:
    llm.requests=[]
    base=pathlib.Path(td)
    home, project = base/"home", base/"project"
    home.mkdir(); project.mkdir()
    password=secrets.token_urlsafe(27)
    env={"PATH":os.environ["PATH"],"HOME":str(home),"OPENCODE_PASSWORD":password,"OPENCODE_DISABLE_AUTOUPDATE":"1"}
    for x in ["CONFIG","DATA","CACHE","STATE"]: env["XDG_"+x+"_HOME"]=str(home/x.lower())
    for name in [".opencode",".project"]: shutil.copytree(T/name,project/name)
    shutil.copyfile(T/"AGENTS.md", project/"AGENTS.md")
    cfg=json.loads((T/"opencode.json").read_text())
    cfg["providers"]={"fixture":{"package":"@opencode/ai/providers/openai-compatible","settings":{"baseURL":f"http://127.0.0.1:{llm.server_port}/v1"},"models":{"demo":{"name":"Fixture demo","capabilities":{"tools":True}}}}}
    (project/"opencode.json").write_text(json.dumps(cfg))
    subprocess.run(["git","init","-q"],cwd=project,env=env,check=True)
    version=subprocess.check_output([B,"--version"],cwd=project,env=env,text=True).strip()
    assert version=="opencode v2.4.4",version
    initial={p.relative_to(project):p.read_bytes() for p in project.rglob("*") if p.is_file() and ".git" not in p.parts}
    threading.Thread(target=llm.serve_forever, daemon=True).start()
    with socket.socket() as sock: sock.bind(("127.0.0.1",0)); port=sock.getsockname()[1]
    auth="Basic "+base64.b64encode(("opencode:"+password).encode()).decode()
    with (base/"server.log").open("w+") as log:
        proc=subprocess.Popen([B,"serve","--hostname","127.0.0.1","--port",str(port)],cwd=project,env=env,stdout=log,stderr=log)
        def request(path,payload=None):
            data=None if payload is None else json.dumps(payload).encode()
            req=urllib.request.Request(f"http://127.0.0.1:{port}/api"+path,data,{"Content-Type":"application/json","Authorization":auth})
            with urllib.request.urlopen(req,timeout=10) as f:
                raw=f.read(); return f.status, json.loads(raw) if raw else None
        try:
            for i in range(60):
                try: request("/session"); break
                except urllib.error.URLError: time.sleep(.15)
            for name,args,needed,role in (
                ("arbeit-plan","AUDIT-SCOPE-551","AUDIT-SCOPE-551","projekt-plan"),
                ("arbeit-status","","Berichte Auftrag","projekt-plan"),
                ("arbeit-step","T-999","T-999","projekt-plan"),
                ("arbeit-ausfuehren","T-999","T-999","projekt-step"),
                ("repo-inventory","AUDIT-INVENTORY-112","AUDIT-INVENTORY-112","projekt-plan"),
                ("readme-draft","AUDIT-README-113","AUDIT-README-113","projekt-plan"),
                ("analyze","AUDIT-ANALYSIS-114","AUDIT-ANALYSIS-114","projekt-plan"),
                ("bug-dataflow","AUDIT-DATAFLOW-115","AUDIT-DATAFLOW-115","projekt-plan"),
                ("project-context","AUDIT-CONTEXT-116","AUDIT-CONTEXT-116","projekt-plan"),
                ("git-checkpoint","AUDIT-GIT-117","AUDIT-GIT-117","projekt-plan"),
                ("arbeit-abschluss","AUDIT-CLOSEOUT-118","AUDIT-CLOSEOUT-118","projekt-plan")):
                _,resp=request("/session",{"title":name,"location":{"directory":str(project)},"agent":"projekt-plan","model":{"providerID":"fixture","id":"demo"}})
                sid=resp["data"]["id"]
                previous=len(llm.requests)
                status,_=request(f"/session/{sid}/command",{"name":name,"text":args})
                assert status==204,(status,name)
                for _ in range(80):
                    _,msgs=request(f"/session/{sid}/message")
                    if "COMMAND_FIXTURE_OK" in json.dumps(msgs): break
                    time.sleep(.15)
                else: raise RuntimeError(f"Ergebnis des Testanbieters fehlt: {name}")
                relevant=llm.requests[previous:]
                requests=[d for d in relevant if needed in json.dumps(d["messages"],ensure_ascii=False)]
                assert requests,name
                if role == "projekt-plan":
                    for recorded in requests:
                        tool_names={t.get("function",{}).get("name") for t in recorded.get("tools",[])}
                        assert "read" in tool_names, tool_names
                        assert not tool_names.intersection({"edit","shell","subagent","execute"}), tool_names
                _,after=request(f"/session/{sid}")
                assert after["data"]["agent"]==role,(name, after["data"]["agent"])
                print(f"PASS /{name}: nativer POST session.command 204, expandierter Prompt beim Loopback-Testanbieter, Rolle {role}, Antwortmarker gespeichert")
            after={p.relative_to(project):p.read_bytes() for p in project.rglob("*") if p.is_file() and ".git" not in p.parts}
            assert after==initial
            print("PASS Projektbytes unverändert (Testanbieter hat keine Tools aufgerufen; kein Nachweis einer verweigerten Berechtigung)")
        except:
            log.seek(0); print(log.read()[-6000:]); raise
        finally:
            proc.terminate(); proc.wait(timeout=10); llm.shutdown()
