"""Exportação de relatório HTML."""
from html import escape
from pathlib import Path
from datetime import datetime
from app.database.db import list_runs

def export_html(destination=None):
    target = Path(destination) if destination else Path(__file__).resolve().parents[2] / "reports" / "qa-report.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    rows = list_runs(500)
    body = "".join(
        f"<tr><td>{escape(str(r['created_at']))}</td><td>{escape(r['category'])}</td><td>{escape(r['name'])}</td><td>{escape(str(r['status_code'] or '-'))}</td><td>{escape(r['result'])}</td><td>{escape(str(r['elapsed_ms'] or '-'))}</td></tr>"
        for r in rows
    ) or "<tr><td colspan='6'>Nenhum teste registrado.</td></tr>"
    html = f"""<!doctype html><html lang='pt-br'><meta charset='utf-8'><title>Leonardo QA Lab - Relatório</title>
<style>body{{font:15px Segoe UI,Arial;background:#101522;color:#eef4ff;padding:32px}}h1{{color:#54b9ff}}table{{border-collapse:collapse;width:100%;background:#1d293b}}th,td{{padding:12px;border-bottom:1px solid #344258;text-align:left}}th{{background:#263750}}</style>
<h1>Leonardo QA Lab</h1><p>Relatório de execução · {datetime.now().astimezone():%d/%m/%Y %H:%M}</p>
<table><thead><tr><th>Data</th><th>Categoria</th><th>Teste</th><th>HTTP</th><th>Resultado</th><th>Tempo (ms)</th></tr></thead><tbody>{body}</tbody></table></html>"""
    target.write_text(html, encoding="utf-8")
    return target
