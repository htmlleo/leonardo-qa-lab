# Leonardo QA Lab

**Advanced Software Testing Platform** — projeto de portfólio de **Leonardo Estevão Alves**.

Aplicação desktop em Python com interface Tkinter para executar requisições HTTP reais, validar APIs, verificar disponibilidade básica de sites, registrar execuções em SQLite e exportar relatórios HTML.

## Funcionalidades
- Dashboard com métricas de testes.
- API Testing: GET, POST, PUT, PATCH e DELETE, corpo JSON opcional, status HTTP, tempo de resposta e conteúdo recebido.
- Web Testing: verificação básica de disponibilidade HTTP.
- Histórico local em SQLite.
- Exportação de relatório HTML.
- Testes automatizados com pytest.

## Instalação (Windows)
```powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

## Testes
```powershell
python -m pytest -v
```

## Estrutura
`main.py` inicia a aplicação. O código fica em `app/interface`, `app/modules` e `app/database`; os testes ficam em `tests/`.

## Uso responsável
Teste somente APIs e sites próprios, de demonstração ou para os quais você tenha autorização. A aplicação realiza requisições HTTP reais; não envie credenciais nem dados sensíveis.

## Autor
**Leonardo Estevão Alves** · Python · QA · Testes de API · Automação · Desenvolvimento de software
