from app.database import qa_repository as repo
def test_case_lifecycle(tmp_path,monkeypatch):
 from app.database import db
 monkeypatch.setattr(db,"DB_PATH",tmp_path/"qa.sqlite3"); repo.initialize_qa()
 cid=repo.create_case("Login válido",objective="Autenticar",steps=["Abrir","Enviar"],expected="HTTP 200")
 assert repo.list_cases()[0]["steps"]==["Abrir","Enviar"]
 repo.update_case_status(cid,"Passed"); assert repo.list_cases()[0]["status"]=="Passed"
def test_defect_lifecycle(tmp_path,monkeypatch):
 from app.database import db
 monkeypatch.setattr(db,"DB_PATH",tmp_path/"bugs.sqlite3"); repo.initialize_qa()
 bug=repo.create_defect("Login quebrado",severity="High")
 assert repo.list_defects()[0]["id"]==bug
