import os

import requests

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000").rstrip("/")
CALL_LLM = os.getenv("CALL_LLM", "0") == "1"


def post(path, payload):
    return requests.post(BASE_URL + path, json=payload, timeout=60)


def test_openapi(base_url):
    r = requests.get(base_url + "/openapi.json", timeout=10)
    assert r.status_code == 200
    schema = r.json()
    for path in ["/ask", "/ask_rag", "/ask_rag_langchain"]:
        assert path in schema["paths"], f"缺少接口 {path}"


def test_invalid_body_returns_unified_error(base_url):
    r = post("/ask_rag", {"wrong_field": "x"})
    assert r.status_code == 422
    body = r.json()
    assert body["status"] == "error"
    assert body["code"] == "INVALID_REQUEST"
    assert "message" in body


def test_empty_question_falls_back_without_llm(base_url):
    r = post("/ask_rag", {"question": ""})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "success"
    assert body["retrieved_context"] == ""
    assert "没有相关规定" in body["answer"]


def test_unrelated_question_falls_back_without_llm(base_url):
    r = post("/ask_rag", {"question": "今天天气怎么样"})
    assert r.status_code == 200
    body = r.json()
    assert body["retrieved_context"] == ""
    assert "没有相关规定" in body["answer"]


def test_unrelated_question_falls_back_langchain_route(base_url):
    # 关键词检索是“命中任意一字就返回”，所以这里用库中一个字都不出现的问题
    r = post("/ask_rag_langchain", {"question": "量子纠缠"})
    assert r.status_code == 200
    body = r.json()
    assert body["retrieved_context"] == ""
    assert "没有相关规定" in body["answer"]


def test_ask_route_fallback_echoes_question(base_url):
    r = post("/ask", {"question": "今天天气怎么样", "tone": "温和礼貌"})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "success"
    assert body["question"] == "今天天气怎么样"
    assert body["retrieved_context"] == ""


def test_empty_question_on_ask_route_falls_back(base_url):
    r = post("/ask", {"question": ""})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "success"
    assert body["retrieved_context"] == ""


def test_retrieval_hit_returns_context(base_url):
    if not CALL_LLM:
        import pytest
        pytest.skip("会调用大模型；设 CALL_LLM=1 再跑")
    r = post("/ask_rag", {"question": "年假有几天"})
    assert r.status_code == 200
    body = r.json()
    assert "年假" in body["retrieved_context"]
    assert body["answer"]
