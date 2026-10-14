"""T5.0 local model-load check (vnsoc.run.model_load): tag matching, summary fields, failures recorded."""


def test_model_load_summary_and_failures():
    from vnsoc.run.model_load import check_model, same_tag

    assert same_tag("vistral-7b-chat-vnsoc", "vistral-7b-chat-vnsoc:latest") and not same_tag("qwen3:8b", "qwen3:4b")
    tags = [{"name": "qwen3:8b", "digest": "500a1f06", "details": {"quantization_level": "Q4_K_M",
                                                                     "parameter_size": "8.2B", "format": "gguf"}}]
    seen = []

    def post(path, body):
        seen.append(body)
        n = len(seen)
        if n == 3:
            raise TimeoutError("chậm")
        return {"message": {"content": "Hà Nội.\nĐÁP ÁN: Hà Nội" if n == 1 else "12 tháng"},
                "eval_count": 10, "eval_duration": 1e9, "load_duration": 2.5e9,
                "done_reason": "length" if n == 2 else "stop"}

    m = {"key": "qwen3_8b", "ollama_tag": "qwen3:8b", "quantization": "GGUF Q4_K_M", "think": False}
    r = check_model(m, 3, post=post, tags=tags)
    assert seen[0]["think"] is False and seen[0]["options"]["temperature"] == 0.0
    assert r["requests"] == 3 and r["requests_ok"] == 2 and r["errors"] == ["TimeoutError: chậm"]
    assert r["answer_line"] == 1 and r["answers"] == ["Hà Nội", None] and r["truncated"] == 1
    assert r["tokens_out_per_s"] == 10.0 and r["load_s"] == 2.5 and r["loaded"] is False   # one request failed
    missing = check_model(dict(m, ollama_tag="sailor2:8b"), 3, post=post, tags=tags)
    assert missing["loaded"] is False and "chưa có" in missing["errors"][0]
