"""Interface desktop do Leonardo QA Lab."""
import json
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from app.database.db import initialize, save_run, list_runs, summary
from app.modules.api_tester import execute_request, parse_json_object
from app.modules.web_tester import check_website
from app.modules.reports import export_html
from app.database.qa_repository import initialize_qa, create_case, list_cases, create_defect, list_defects

class LeonardoQALab:
    def __init__(self, root):
        self.root = root
        self.root.title("Leonardo QA Lab | Advanced Software Testing Platform")
        self.root.geometry("1120x720")
        self.root.minsize(900, 600)
        self.c = {"bg":"#101522","side":"#171F30","panel":"#1D293B","blue":"#38A8F5","white":"#F4F7FC","muted":"#A3AEC2","green":"#43C59E","red":"#FF6B6B"}
        root.configure(bg=self.c["bg"])
        initialize()
        initialize_qa()
        self._style()
        self._layout()
        self.dashboard()

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=self.c["panel"], foreground=self.c["white"], fieldbackground=self.c["panel"], rowheight=29)
        style.configure("Treeview.Heading", background=self.c["side"], foreground=self.c["white"], font=("Segoe UI", 9, "bold"))

    def _layout(self):
        self.side = tk.Frame(self.root, bg=self.c["side"], width=225)
        self.side.pack(side="left", fill="y")
        self.side.pack_propagate(False)
        self.main = tk.Frame(self.root, bg=self.c["bg"])
        self.main.pack(side="right", fill="both", expand=True)
        tk.Label(self.side, text="LEONARDO", font=("Segoe UI", 20, "bold"), fg=self.c["white"], bg=self.c["side"]).pack(anchor="w", padx=20, pady=(28, 0))
        tk.Label(self.side, text="QA LAB  /  v1.0", font=("Segoe UI", 9, "bold"), fg=self.c["blue"], bg=self.c["side"]).pack(anchor="w", padx=21, pady=(2, 28))
        for label, action in [("Dashboard", self.dashboard), ("API Testing", self.api_page), ("Web Testing", self.web_page), ("Histórico", self.history), ("Relatórios", self.report), ("Casos QA", self.qa_cases), ("Defeitos", self.qa_defects)]:
            tk.Button(self.side, text="   " + label, command=action, anchor="w", font=("Segoe UI", 11), fg=self.c["white"], bg=self.c["side"], activebackground="#263750", activeforeground=self.c["blue"], relief="flat", bd=0, padx=12, pady=13, cursor="hand2").pack(fill="x", padx=8, pady=2)
        tk.Frame(self.side, bg="#344258", height=1).pack(fill="x", padx=16, pady=22)
        tk.Label(self.side, text="DESENVOLVIDO POR", font=("Segoe UI", 8, "bold"), fg=self.c["muted"], bg=self.c["side"]).pack(anchor="w", padx=20)
        tk.Label(self.side, text="Leonardo Estevão Alves", font=("Segoe UI", 9), fg=self.c["white"], bg=self.c["side"]).pack(anchor="w", padx=20, pady=5)

    def clear(self):
        for widget in self.main.winfo_children():
            widget.destroy()

    def heading(self, title, subtitle):
        tk.Label(self.main, text=title, font=("Segoe UI", 24, "bold"), fg=self.c["white"], bg=self.c["bg"]).pack(anchor="w", padx=28, pady=(26, 3))
        tk.Label(self.main, text=subtitle, font=("Segoe UI", 10), fg=self.c["muted"], bg=self.c["bg"]).pack(anchor="w", padx=29, pady=(0, 18))

    def button(self, parent, label, command):
        return tk.Button(parent, text=label, command=command, font=("Segoe UI", 10, "bold"), fg="#08111D", bg=self.c["blue"], activebackground="#75CCFF", relief="flat", padx=15, pady=9, cursor="hand2")

    def dashboard(self):
        self.clear()
        self.heading("Dashboard", "Visão geral das execuções e da qualidade dos sistemas testados.")
        data = summary()
        row = tk.Frame(self.main, bg=self.c["bg"])
        row.pack(fill="x", padx=20, pady=8)
        for label, value, color in [("TOTAL DE TESTES", data["total"], self.c["blue"]), ("APROVADOS", data["passed"], self.c["green"]), ("REPROVADOS", data["failed"], self.c["red"]), ("TAXA DE SUCESSO", str(data["rate"]) + "%", self.c["blue"])]:
            card = tk.Frame(row, bg=self.c["panel"], padx=15, pady=16)
            card.pack(side="left", fill="both", expand=True, padx=7)
            tk.Label(card, text=label, font=("Segoe UI", 8, "bold"), fg=self.c["muted"], bg=self.c["panel"]).pack(anchor="w")
            tk.Label(card, text=str(value), font=("Segoe UI", 25, "bold"), fg=color, bg=self.c["panel"]).pack(anchor="w", pady=(8, 0))
        tk.Label(self.main, text="EXECUÇÕES RECENTES", font=("Segoe UI", 11, "bold"), fg=self.c["white"], bg=self.c["bg"]).pack(anchor="w", padx=29, pady=(22, 8))
        self.table(self.main, 8)

    def table(self, parent, limit=100):
        frame = tk.Frame(parent, bg=self.c["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=(0, 18))
        cols = ("date", "category", "name", "status", "result", "time")
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        labels = ("Data", "Categoria", "Teste", "HTTP", "Resultado", "Tempo (ms)")
        widths = (145, 95, 280, 65, 90, 90)
        for col, label, width in zip(cols, labels, widths):
            tree.heading(col, text=label)
            tree.column(col, width=width, anchor="w")
        for item in list_runs(limit):
            tree.insert("", "end", values=(item["created_at"], item["category"], item["name"], item["status_code"] or "-", item["result"], item["elapsed_ms"] if item["elapsed_ms"] is not None else "-"))
        tree.pack(fill="both", expand=True)

    def api_page(self):
        self.clear()
        self.heading("API Testing", "Execute requisições HTTP e inspecione as respostas.")
        panel = tk.Frame(self.main, bg=self.c["panel"], padx=18, pady=15)
        panel.pack(fill="x", padx=28, pady=8)
        tk.Label(panel, text="URL", fg=self.c["white"], bg=self.c["panel"]).grid(row=0, column=0, sticky="w")
        self.url = tk.Entry(panel, font=("Segoe UI", 10), bg="#111A29", fg=self.c["white"], insertbackground="white", relief="flat")
        self.url.insert(0, "https://jsonplaceholder.typicode.com/posts/1")
        self.url.grid(row=1, column=0, sticky="ew", pady=(5, 12), ipady=8)
        tk.Label(panel, text="MÉTODO", fg=self.c["white"], bg=self.c["panel"]).grid(row=0, column=1, sticky="w", padx=(12, 0))
        self.method = ttk.Combobox(panel, values=["GET", "POST", "PUT", "PATCH", "DELETE"], state="readonly", width=12)
        self.method.set("GET")
        self.method.grid(row=1, column=1, padx=(12, 0))
        panel.columnconfigure(0, weight=1)
        tk.Label(panel, text="CORPO JSON (opcional)", fg=self.c["muted"], bg=self.c["panel"]).grid(row=2, column=0, columnspan=2, sticky="w")
        self.body = tk.Text(panel, height=4, bg="#111A29", fg=self.c["white"], insertbackground="white", font=("Consolas", 9), relief="flat")
        self.body.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(5, 0))
        self.button(panel, "▶  EXECUTAR TESTE", self.run_api).grid(row=4, column=0, sticky="w", pady=(12, 0))
        self.api_status = tk.Label(panel, text="Pronto para executar.", fg=self.c["muted"], bg=self.c["panel"])
        self.api_status.grid(row=4, column=1, sticky="e")
        tk.Label(self.main, text="RESPOSTA / EVIDÊNCIA", font=("Segoe UI", 10, "bold"), fg=self.c["white"], bg=self.c["bg"]).pack(anchor="w", padx=28, pady=(15, 6))
        self.output = tk.Text(self.main, bg="#0B111D", fg="#CDE6FF", font=("Consolas", 9), relief="flat", wrap="word")
        self.output.pack(fill="both", expand=True, padx=28, pady=(0, 18))
        self.output.insert("end", "A resposta da API aparecerá aqui.\n")

    def run_api(self):
        try:
            body = parse_json_object(self.body.get("1.0", "end"))
        except ValueError as exc:
            messagebox.showerror("JSON inválido", str(exc))
            return
        self.api_status.config(text="Executando...", fg=self.c["blue"])
        self.output.delete("1.0", "end")
        threading.Thread(target=self._api_worker, args=(self.url.get().strip(), self.method.get(), body), daemon=True).start()

    def _api_worker(self, url, method, body):
        try:
            result = execute_request(url, method, body)
            verdict = "PASS" if result["success"] else "FAIL"
            save_run("API", f"{method} {url}", verdict, result, method, url, result["status_code"], result["elapsed_ms"])
            payload = json.dumps(result["body"], ensure_ascii=False, indent=2) if isinstance(result["body"], (dict, list)) else str(result["body"])
            text = f"RESULTADO: {verdict}\nHTTP STATUS: {result['status_code']}\nTEMPO: {result['elapsed_ms']} ms\nFORMATO: {result['content_type']}\nTAMANHO: {result['response_bytes']} bytes\nURL: {result['url']}\n\nRESPOSTA:\n{payload}"
        except Exception as exc:
            save_run("API", f"{method} {url}", "FAIL", {"error": str(exc)}, method, url)
            verdict, text = "FAIL", f"FALHA NA EXECUÇÃO\n{exc}"
        self.root.after(0, lambda: self._show_result(text, verdict))

    def _show_result(self, text, verdict):
        self.output.delete("1.0", "end")
        self.output.insert("end", text)
        self.api_status.config(text="Concluído: " + verdict, fg=self.c["green"] if verdict == "PASS" else self.c["red"])

    def web_page(self):
        self.clear()
        self.heading("Web Testing", "Verificação básica de disponibilidade HTTP de sites autorizados.")
        panel = tk.Frame(self.main, bg=self.c["panel"], padx=20, pady=20)
        panel.pack(fill="x", padx=28, pady=8)
        tk.Label(panel, text="URL DO SITE", fg=self.c["white"], bg=self.c["panel"]).pack(anchor="w")
        self.web_url = tk.Entry(panel, font=("Segoe UI", 10), bg="#111A29", fg=self.c["white"], insertbackground="white", relief="flat")
        self.web_url.insert(0, "https://example.com")
        self.web_url.pack(fill="x", pady=8, ipady=8)
        self.button(panel, "VERIFICAR DISPONIBILIDADE", self.run_web).pack(anchor="w")
        self.web_output = tk.Text(self.main, bg="#0B111D", fg="#CDE6FF", font=("Consolas", 10), relief="flat")
        self.web_output.pack(fill="both", expand=True, padx=28, pady=18)

    def run_web(self):
        url = self.web_url.get().strip()
        self.web_output.delete("1.0", "end")
        self.web_output.insert("end", "Verificando...\n")
        def worker():
            try:
                result = check_website(url)
                verdict = "PASS" if result["success"] else "FAIL"
                save_run("WEB", url, verdict, result, "GET", url, result["status_code"], result["elapsed_ms"])
                text = f"RESULTADO: {verdict}\nHTTP: {result['status_code']}\nTEMPO: {result['elapsed_ms']} ms\nURL: {result['url']}"
            except Exception as exc:
                save_run("WEB", url, "FAIL", {"error": str(exc)}, "GET", url)
                text = "FALHA: " + str(exc)
            self.root.after(0, lambda: (self.web_output.delete("1.0", "end"), self.web_output.insert("end", text)))
        threading.Thread(target=worker, daemon=True).start()

    def history(self):
        self.clear()
        self.heading("Histórico de testes", "Execuções armazenadas localmente em SQLite.")
        self.table(self.main, 200)

    def report(self):
        path = filedialog.asksaveasfilename(title="Salvar relatório HTML", defaultextension=".html", initialfile="leonardo-qa-report.html", filetypes=[("Relatório HTML", "*.html")])
        if not path:
            return
        try:
            saved = export_html(path)
            messagebox.showinfo("Relatório exportado", f"Relatório salvo em:\n{saved}")
        except Exception as exc:
            messagebox.showerror("Erro", str(exc))

def run_app():
    root = tk.Tk()
    LeonardoQALab(root)
    root.mainloop()

    def qa_cases(self):
        self.clear()
        self.heading("Casos de teste", "Gerencie cenários, prioridades e resultados esperados.")
        p=tk.Frame(self.main,bg=self.c["panel"],padx=16,pady=14); p.pack(fill="x",padx=28,pady=8)
        self.ct=tk.Entry(p,bg="#111A29",fg=self.c["white"],insertbackground="white"); self.ct.insert(0,"Título do caso"); self.ct.pack(fill="x",pady=5,ipady=7)
        self.co=tk.Entry(p,bg="#111A29",fg=self.c["white"],insertbackground="white"); self.co.insert(0,"Objetivo"); self.co.pack(fill="x",pady=5,ipady=7)
        self.ce=tk.Entry(p,bg="#111A29",fg=self.c["white"],insertbackground="white"); self.ce.insert(0,"Resultado esperado"); self.ce.pack(fill="x",pady=5,ipady=7)
        self.cp=ttk.Combobox(p,values=["Low","Medium","High","Critical"],state="readonly"); self.cp.set("Medium"); self.cp.pack(anchor="w",pady=5)
        self.button(p,"＋ CADASTRAR CASO",self.add_qa_case).pack(anchor="w",pady=6)
        self.qt=ttk.Treeview(self.main,columns=("id","title","priority","status","expected"),show="headings")
        for c,l,w in [("id","ID",50),("title","Caso",250),("priority","Prioridade",100),("status","Status",100),("expected","Esperado",300)]: self.qt.heading(c,text=l); self.qt.column(c,width=w)
        self.qt.pack(fill="both",expand=True,padx=28,pady=12); self.refresh_qa_cases()
    def refresh_qa_cases(self):
        for x in self.qt.get_children(): self.qt.delete(x)
        for x in list_cases(): self.qt.insert("","end",values=(x["id"],x["title"],x["priority"],x["status"],x["expected"]))
    def add_qa_case(self):
        try:
            create_case(self.ct.get(),objective=self.co.get(),expected=self.ce.get(),priority=self.cp.get())
            self.refresh_qa_cases(); messagebox.showinfo("QA","Caso cadastrado.")
        except Exception as e: messagebox.showerror("QA",str(e))
    def qa_defects(self):
        self.clear(); self.heading("Defeitos", "Registre e classifique defeitos encontrados nos testes.")
        p=tk.Frame(self.main,bg=self.c["panel"],padx=16,pady=14); p.pack(fill="x",padx=28,pady=8)
        self.dt=tk.Entry(p,bg="#111A29",fg=self.c["white"],insertbackground="white"); self.dt.insert(0,"Título do defeito"); self.dt.pack(fill="x",pady=5,ipady=7)
        self.dd=tk.Entry(p,bg="#111A29",fg=self.c["white"],insertbackground="white"); self.dd.insert(0,"Descrição e passos para reproduzir"); self.dd.pack(fill="x",pady=5,ipady=7)
        self.ds=ttk.Combobox(p,values=["Low","Medium","High","Critical"],state="readonly"); self.ds.set("Medium"); self.ds.pack(anchor="w",pady=5)
        self.button(p,"＋ REGISTRAR DEFEITO",self.add_qa_defect).pack(anchor="w",pady=6)
        self.qd=ttk.Treeview(self.main,columns=("id","title","severity","status","description"),show="headings")
        for c,l,w in [("id","ID",50),("title","Defeito",220),("severity","Severidade",100),("status","Status",90),("description","Descrição",330)]: self.qd.heading(c,text=l); self.qd.column(c,width=w)
        self.qd.pack(fill="both",expand=True,padx=28,pady=12)
        for x in list_defects(): self.qd.insert("","end",values=(x["id"],x["title"],x["severity"],x["status"],x["description"]))
    def add_qa_defect(self):
        try:
            create_defect(self.dt.get(),self.dd.get(),self.ds.get()); messagebox.showinfo("QA","Defeito registrado."); self.qa_defects()
        except Exception as e: messagebox.showerror("QA",str(e))
