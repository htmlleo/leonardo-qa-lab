"""Advanced HTTP engine with auth, variables, assertions and normalized evidence."""
from __future__ import annotations
import re,time
from dataclasses import dataclass,field
from typing import Any
from urllib.parse import urlparse
import requests
METHODS={"GET","POST","PUT","PATCH","DELETE","HEAD","OPTIONS"}
TOKEN=re.compile(r"\{\{([A-Za-z_][A-Za-z0-9_]*)\}\}")
@dataclass
class Assertion:
    kind:str
    expected:Any
    path:str=""
@dataclass
class RequestSpec:
    name:str
    method:str
    url:str
    headers:dict[str,str]=field(default_factory=dict)
    params:dict[str,Any]=field(default_factory=dict)
    body:Any=None
    auth_type:str="none"
    auth_config:dict[str,str]=field(default_factory=dict)
    timeout:int=15
    assertions:list[Assertion]=field(default_factory=list)
    verify_tls:bool=True
def render_variables(value,variables):
    if isinstance(value,str): return TOKEN.sub(lambda m:str(variables.get(m.group(1),m.group(0))),value)
    if isinstance(value,list): return [render_variables(v,variables) for v in value]
    if isinstance(value,dict): return {k:render_variables(v,variables) for k,v in value.items()}
    return value
def validate_spec(spec):
    parsed=urlparse(spec.url)
    if parsed.scheme not in ("http","https") or not parsed.netloc: raise ValueError("URL inválida: use http:// ou https://.")
    if spec.method.upper() not in METHODS: raise ValueError("Método HTTP não permitido.")
    if not 1<=int(spec.timeout)<=120: raise ValueError("Timeout deve estar entre 1 e 120 segundos.")
    if spec.auth_type not in {"none","bearer","basic","api_key"}: raise ValueError("Autenticação desconhecida.")
def json_path(data,path):
    if not path or path=="$": return data
    if not path.startswith("$."): raise ValueError("JSON path deve começar com $.")
    current=data
    for part in path[2:].replace("[",".").replace("]","").split("."):
        if not part: continue
        current=current[int(part)] if isinstance(current,list) else current[part]
    return current
def evaluate_assertions(response,assertions):
    try: payload=response.json(); is_json=True
    except ValueError: payload=response.text; is_json=False
    results=[]
    for a in assertions:
        try:
            if a.kind=="status": actual=response.status_code
            elif a.kind=="max_time_ms": actual=response.elapsed.total_seconds()*1000
            elif a.kind=="header": actual=response.headers.get(a.path)
            elif a.kind in {"json_equals","json_contains"}:
                if not is_json: raise ValueError("Resposta não é JSON.")
                actual=json_path(payload,a.path)
            else: raise ValueError("Assertion não suportada: "+a.kind)
            passed=actual<=a.expected if a.kind=="max_time_ms" else (a.expected in actual if a.kind=="json_contains" and isinstance(actual,(str,list,dict)) else actual==a.expected)
            results.append({"kind":a.kind,"path":a.path,"expected":a.expected,"actual":actual,"passed":bool(passed)})
        except (KeyError,IndexError,ValueError,TypeError) as exc:
            results.append({"kind":a.kind,"path":a.path,"expected":a.expected,"actual":str(exc),"passed":False})
    return results
def execute(spec,variables=None,session=None):
    variables=variables or {}
    spec=RequestSpec(**{**spec.__dict__,"url":render_variables(spec.url,variables),"headers":render_variables(spec.headers,variables),"params":render_variables(spec.params,variables),"body":render_variables(spec.body,variables),"auth_config":render_variables(spec.auth_config,variables)})
    validate_spec(spec); headers=dict(spec.headers)
    kwargs={"headers":headers,"params":spec.params,"timeout":spec.timeout,"verify":spec.verify_tls}
    if spec.body is not None and spec.method.upper() not in {"GET","HEAD"}: kwargs["json"]=spec.body
    if spec.auth_type=="bearer":
        token=spec.auth_config.get("token","")
        if not token: raise ValueError("Token Bearer não informado.")
        headers["Authorization"]="Bearer "+token
    elif spec.auth_type=="basic":
        user=spec.auth_config.get("username","")
        if not user: raise ValueError("Usuário Basic Auth não informado.")
        kwargs["auth"]=(user,spec.auth_config.get("password",""))
    elif spec.auth_type=="api_key":
        key,value=spec.auth_config.get("key",""),spec.auth_config.get("value","")
        if not key or not value: raise ValueError("Nome e valor da API Key são obrigatórios.")
        if spec.auth_config.get("location","header")=="query": kwargs["params"]={**spec.params,key:value}
        else: headers[key]=value
    client=session or requests.Session(); started=time.perf_counter()
    try: response=client.request(spec.method.upper(),spec.url,**kwargs)
    except requests.Timeout as exc: raise RuntimeError(f"Timeout após {spec.timeout}s.") from exc
    except requests.ConnectionError as exc: raise RuntimeError("Não foi possível conectar ao servidor.") from exc
    except requests.RequestException as exc: raise RuntimeError(f"Erro HTTP: {exc}") from exc
    elapsed=round((time.perf_counter()-started)*1000,2); checks=evaluate_assertions(response,spec.assertions)
    passed=200<=response.status_code<400 and all(x["passed"] for x in checks)
    try: body=response.json(); content_type="JSON"
    except ValueError: body=response.text; content_type=response.headers.get("Content-Type","text")
    return {"name":spec.name,"method":spec.method.upper(),"url":response.url,"status_code":response.status_code,"elapsed_ms":elapsed,"response_bytes":len(response.content),"content_type":content_type,"headers":dict(response.headers),"body":body,"assertions":checks,"assertions_passed":sum(x["passed"] for x in checks),"assertions_total":len(checks),"result":"PASS" if passed else "FAIL"}
