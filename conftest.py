import os

import pytest
import requests

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000").rstrip("/")
CALL_LLM = os.getenv("CALL_LLM", "0") == "1"


def _server_up():
    try:
        r = requests.get(BASE_URL + "/openapi.json", timeout=2)
        return r.status_code == 200
    except Exception:
        return False


@pytest.fixture(scope="session")
def base_url():
    if not _server_up():
        pytest.skip(f"服务未启动：{BASE_URL}（先在 ai-rag-chat 目录运行 uvicorn app.main:app）")
    return BASE_URL
