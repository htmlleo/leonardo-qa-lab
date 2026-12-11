"""Verificação básica de disponibilidade de sites."""
from app.modules.api_tester import execute_request

def check_website(url, timeout=15):
    result = execute_request(url, "GET", timeout=timeout)
    result["check"] = "website_availability"
    return result
