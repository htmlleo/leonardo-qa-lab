# Leonardo QA Lab — Professional Edition
**Plataforma de qualidade de software** desenvolvida por **Leonardo Estevão Alves**.

Aplicação desktop Python para testes HTTP/API, autenticação, assertions automatizadas, coleções reutilizáveis, gerenciamento de casos de teste e rastreamento de defeitos.

## Recursos
- API Engine: GET, POST, PUT, PATCH, DELETE, HEAD e OPTIONS; headers, query params, JSON, timeout e latência.
- Autenticação Bearer, Basic Auth e API Key em header ou query. Credenciais são usadas em memória e não são persistidas automaticamente.
- Assertions de status HTTP, tempo máximo, headers e JSON path (`$.data.id`, `$.items[0].name`).
- Variáveis `{{nome}}` em URL, headers, parâmetros e body.
- Coleções JSON versionadas para repetir cenários.
- Casos de teste com prioridade/status e registro de defeitos por severidade.
- Histórico SQLite e relatórios HTML.
- Testes unitários e integração com servidor HTTP local; CI em Windows/Linux e Python 3.11–3.13.

## Instalação (Windows)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```
## Testes
```powershell
python -m pytest -v --cov=app --cov-report=term-missing
```
## Estrutura
- `app/modules/api_engine.py`: motor HTTP e assertions.
- `app/modules/collections.py`: coleções JSON.
- `app/database/qa_repository.py`: casos, planos e defeitos.
- `app/interface/dashboard.py`: interface desktop.
- `tests/`: testes unitários e de integração.

## Segurança
Use somente APIs e ambientes autorizados. TLS é validado por padrão. Não compartilhe coleções contendo tokens ou senhas e não desative TLS em produção.

## Autor
**Leonardo Estevão Alves** · Bacharel em Sistemas de Informação · QA · Python · Testes de API
