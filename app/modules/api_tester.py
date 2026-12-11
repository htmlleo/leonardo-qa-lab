"""Motor de requisições HTTP do Leonardo QA Lab."""
import json
import time
from urllib.parse import urlparse
import requests

ALLOWED_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}

def validate_url(url):
    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Informe uma URL completa iniciada por http:// ou https://.")
    return url

def parse_json_object(raw):
    if not raw.strip():
        return {}
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON inválido: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError("O corpo JSON precisa ser um objeto.")
    return value

def execute_request(url, method="GET", body=None, headers=None, timeout=15):
    url = validate_url(url)
    method = method.upper().strip()
    if method not in ALLOWED_METHODS:
        raise ValueError(f"Método HTTP não permitido: {method}")
    if not isinstance(timeout, int) or not 1 <= timeout <= 120:
        raise ValueError("Timeout deve estar entre 1 e 120 segundos.")
    started = time.perf_counter()
    try:
        response = requests.request(method, url, json=body, headers=headers or {}, timeout=timeout)
        elapsed = round((time.perf_counter() - started) * 1000, 2)
        try:
            payload = response.json()
            content_type = "JSON"
        except ValueError:
            payload = response.text
            content_type = response.headers.get("Content-Type", "texto")
        return {
            "success": 200 <= response.status_code < 400,
            "status_code": response.status_code,
            "elapsed_ms": elapsed,
            "method": method,
            "url": response.url,
            "content_type": content_type,
            "headers": dict(response.headers),
            "body": payload,
            "response_bytes": len(response.content),
        }
    except requests.Timeout as exc:
        raise RuntimeError(f"Tempo limite excedido após {timeout}s.") from exc
    except requests.ConnectionError as exc:
        raise RuntimeError("Falha de conexão. Verifique a URL e a rede.") from exc
    except requests.RequestException as exc:
        raise RuntimeError(f"Falha na requisição: {exc}") from exc
