"""Shared fixtures: the real OpenAI SDK with only its HTTP transport faked."""
import importlib
import json
import os

import pytest

# config.py reads the environment when it is imported, so set it first.
os.environ["OPENAI_API_KEY"] = "sk-test"
os.environ["OPENAI_MODEL"] = "gpt-4.1-mini"


def message_item(text):
    return {
        "type": "message", "id": "msg_1", "status": "completed", "role": "assistant",
        "content": [{"type": "output_text", "text": text, "annotations": []}],
    }


def function_call_item(name, arguments, call_id="call_1"):
    return {
        "type": "function_call", "id": "fc_1", "call_id": call_id, "name": name,
        "arguments": json.dumps(arguments), "status": "completed",
    }


def responses_body(*output, response_id="resp_1"):
    """A minimal Responses API reply with the given output items."""
    return {
        "id": response_id, "object": "response", "created_at": 0, "status": "completed",
        "model": "gpt-4.1-mini", "parallel_tool_calls": True, "tool_choice": "auto", "tools": [],
        "output": list(output),
    }


@pytest.fixture()
def openai_http(monkeypatch):
    """Answer the SDK from `replies` and record the JSON bodies it sends.

    `replies` maps a path to (status, json), or to a list of them, one per
    request in order. The SDK builds its own client exactly as in production;
    only the transport of httpx (and httpx2, which newer SDK releases use)
    is replaced.
    """
    requests, replies = [], {}

    for name in ("httpx", "httpx2"):
        try:
            module = importlib.import_module(name)
        except ImportError:
            continue

        def handle_request(self, request, _response=module.Response):
            requests.append(json.loads(request.content or b"{}"))
            reply = replies[request.url.path]
            status, body = reply.pop(0) if isinstance(reply, list) else reply
            return _response(status, json=body)

        monkeypatch.setattr(module.HTTPTransport, "handle_request", handle_request)
    return requests, replies
