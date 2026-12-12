"""SQLite repository for QA cases, plans and defects."""
import json
from app.database.db import connect
def initialize_qa():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS test_cases(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,objective TEXT NOT NULL DEFAULT '',preconditions TEXT NOT NULL DEFAULT '',steps TEXT NOT NULL DEFAULT '[]',expected TEXT NOT NULL DEFAULT '',priority TEXT NOT NULL DEFAULT 'Medium',status TEXT NOT NULL DEFAULT 'Draft',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS test_plans(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,scope TEXT NOT NULL DEFAULT '',status TEXT NOT NULL DEFAULT 'Draft',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS defects(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,description TEXT NOT NULL DEFAULT '',severity TEXT NOT NULL DEFAULT 'Medium',status TEXT NOT NULL DEFAULT 'Open',linked_case_id INTEGER,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(linked_case_id) REFERENCES test_cases(id));
        """)
def create_case(title,objective="",preconditions="",steps=None,expected="",priority="Medium"):
    if not title.strip(): raise ValueError("Título do caso obrigatório.")
    if priority not in {"Low","Medium","High","Critical"}: raise ValueError("Prioridade inválida.")
    with connect() as db:
        cur=db.execute("INSERT INTO test_cases(title,objective,preconditions,steps,expected,priority) VALUES(?,?,?,?,?,?)",(title.strip(),objective,preconditions,json.dumps(steps or [],ensure_ascii=False),expected,priority)); return cur.lastrowid
def list_cases():
    with connect() as db: rows=db.execute("SELECT * FROM test_cases ORDER BY id DESC").fetchall()
    result=[dict(x) for x in rows]
    for x in result: x["steps"]=json.loads(x["steps"])
    return result
def update_case_status(case_id,status):
    if status not in {"Draft","Ready","Passed","Failed","Blocked"}: raise ValueError("Status inválido.")
    with connect() as db:
        cur=db.execute("UPDATE test_cases SET status=? WHERE id=?",(status,case_id))
        if not cur.rowcount: raise LookupError("Caso não encontrado.")
def create_plan(name,scope=""):
    if not name.strip(): raise ValueError("Nome do plano obrigatório.")
    with connect() as db: return db.execute("INSERT INTO test_plans(name,scope) VALUES(?,?)",(name.strip(),scope)).lastrowid
def create_defect(title,description="",severity="Medium",linked_case_id=None):
    if not title.strip(): raise ValueError("Título do defeito obrigatório.")
    if severity not in {"Low","Medium","High","Critical"}: raise ValueError("Severidade inválida.")
    with connect() as db: return db.execute("INSERT INTO defects(title,description,severity,linked_case_id) VALUES(?,?,?,?)",(title.strip(),description,severity,linked_case_id)).lastrowid
def list_defects():
    with connect() as db: return [dict(x) for x in db.execute("SELECT * FROM defects ORDER BY id DESC").fetchall()]
