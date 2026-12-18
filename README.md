# rag-api-tests

针对 [ai-rag-chat](https://github.com/chenlong-2004/ai-rag-chat) 的 **接口自动化测试**（pytest + requests）。
只覆盖“不调用大模型”的契约路径，跑一遍不花 API 额度。

## 覆盖点

| 用例 | 验证什么 |
|---|---|
| `test_openapi` | 三个接口都在 OpenAPI 里 |
| `test_invalid_body_returns_unified_error` | 参数缺失 → 422 + `INVALID_REQUEST` 统一错误体 |
| `test_empty_question_falls_back_without_llm` | 空问题 → 不调模型、走兜底 |
| `test_unrelated_question_falls_back_without_llm` | 无匹配 → `retrieved_context=""` + 兜底话术 |
| `test_unrelated_question_falls_back_langchain_route` | `/ask_rag_langchain` 关键词通道同样兜底 |
| `test_ask_route_fallback_echoes_question` | `/ask` 回显 question、tone 不影响兜底 |
| `test_retrieval_hit_returns_context` | 命中路径（**需 CALL_LLM=1**，会花额度） |

## 怎么跑

```bash
# 1) 先把 ai-rag-chat 跑起来
cd ai-rag-chat
uvicorn app.main:app --port 8000

# 2) 另开一个终端
cd rag-api-tests
pip install -r requirements.txt
pytest
```

默认只跑不调模型的用例；要跑“命中”用例：

```bash
CALL_LLM=1 pytest
```

如果服务没起，整套会 skip 并提示。

## 为什么这样写

- 每个用例只测一个断言点，失败时能直接看出是“校验没拦住”还是“兜底没触发”
- 空问题 / 无关问题 / 参数错三种最常见的坏输入都覆盖
- 统一错误体（status + code）也断言了，接口契约变了测试会先红
