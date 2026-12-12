"""Versioned JSON collections for repeatable API scenarios."""
import json
from pathlib import Path
from app.modules.api_engine import RequestSpec,Assertion
FORMAT_VERSION=1
def save_collection(path,name,requests_data,variables=None):
    target=Path(path); target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps({"format":"leonardo-qa-collection","version":FORMAT_VERSION,"name":name,"variables":variables or {},"requests":requests_data},ensure_ascii=False,indent=2),encoding="utf-8")
    return target
def load_collection(path):
    data=json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("format")!="leonardo-qa-collection" or data.get("version")!=FORMAT_VERSION: raise ValueError("Formato ou versão incompatível.")
    if not isinstance(data.get("requests"),list): raise ValueError("Coleção sem lista de requisições.")
    return data
def spec_from_dict(data):
    values=dict(data); values["assertions"]=[Assertion(**a) for a in values.get("assertions",[])]
    return RequestSpec(**values)
