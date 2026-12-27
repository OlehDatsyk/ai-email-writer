import json

import pytest

import app as app_module
from config import Config
from tests.conftest import function_call_item, message_item, responses_body

EMAIL = {
    "subject": "Following up on our call",
    "greeting": "Hi Sam,",
    "body": "Thanks again for your time on Tuesday.",
    "closing": "Best,",
    "signature": "Alex",
    "full_email": "Hi Sam,\n\nThanks again for your time on Tuesday.\n\nBest,\nAlex",
}


@pytest.fixture()
def client():
    app_module._email_service = None  # the service caches its OpenAI client per process
    yield app_module.app.test_client()
    app_module._email_service = None


@pytest.mark.parametrize("path", ["/", "/static/style.css", "/static/script.js"])
def test_page_and_assets_are_served(client, path):
    assert client.get(path).status_code == 200


def test_health(client):
    assert client.get("/api/health").get_json() == {
        "status": "ok", "openai_api_key_configured": True, "model": "gpt-4.1-mini",
    }


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        ({"email_type": "memo", "tone": "friendly"}, "Invalid email_type 'memo'"),
        ({"email_type": "follow_up", "tone": "angry"}, "Invalid tone 'angry'"),
        ({"email_type": "custom", "tone": "formal"}, "custom_prompt is required"),
        ({"email_type": "follow_up", "tone": "formal", "temperature": 5}, "between 0.0 and 2.0"),
        ({"email_type": "follow_up", "tone": "formal", "temperature": "hot"}, "Invalid request payload"),
        ([1], "must be a JSON object"),
    ],
)
def test_generate_rejects_bad_input(client, payload, message):
    response = client.post("/api/generate", json=payload)
    assert response.status_code == 400
    assert message in response.get_json()["error"]


def test_generate_runs_the_tool_call_and_structured_output(client, openai_http):
    requests, replies = openai_http
    replies["/v1/responses"] = [
        (200, responses_body(function_call_item(
            "select_email_template", {"email_type": "follow_up", "tone": "friendly"}), response_id="resp_1")),
        (200, responses_body(message_item("Ready to write."), response_id="resp_2")),
        (200, responses_body(message_item(json.dumps(EMAIL)), response_id="resp_3")),
    ]

    response = client.post("/api/generate", json={
        "email_type": "follow_up", "tone": "friendly", "recipient_name": "Sam",
        "sender_name": "Alex", "key_points": "Tuesday call", "temperature": 0.5,
    })

    assert response.status_code == 200
    assert response.get_json() == {"success": True, "data": EMAIL}

    first, tool_result, final = requests
    assert first["tools"][0]["name"] == "select_email_template"
    assert first["temperature"] == 0.5
    assert first["max_output_tokens"] == Config.MAX_OUTPUT_TOKENS
    assert "Sam" in first["input"][1]["content"]

    assert tool_result["previous_response_id"] == "resp_1"
    output = tool_result["input"][0]
    assert output["type"] == "function_call_output"
    assert output["call_id"] == "call_1"
    guidelines = json.loads(output["output"])
    assert (guidelines["email_type"], guidelines["tone"]) == ("follow_up", "friendly")

    assert final["previous_response_id"] == "resp_2"
    assert final["text"]["format"]["type"] == "json_schema"
    assert final["text"]["format"]["strict"] is True


def test_generate_reports_api_errors_as_502(client, openai_http):
    _, replies = openai_http
    replies["/v1/responses"] = (400, {"error": {"message": "model not found", "type": "invalid_request_error"}})

    response = client.post("/api/generate", json={"email_type": "thank_you", "tone": "formal"})

    assert response.status_code == 502
    assert "OpenAI API error" in response.get_json()["error"]


def test_generate_reports_malformed_output_as_502(client, openai_http):
    _, replies = openai_http
    replies["/v1/responses"] = [
        (200, responses_body(message_item("No tools needed."), response_id="resp_1")),
        (200, responses_body(message_item("not json"), response_id="resp_2")),
    ]

    response = client.post("/api/generate", json={"email_type": "thank_you", "tone": "formal"})

    assert response.status_code == 502
    assert "Failed to parse" in response.get_json()["error"]


def test_generate_without_api_key_explains_the_setup(client, monkeypatch):
    monkeypatch.setattr(Config, "OPENAI_API_KEY", "")

    response = client.post("/api/generate", json={"email_type": "thank_you", "tone": "formal"})

    assert response.status_code == 502
    assert "OPENAI_API_KEY is missing" in response.get_json()["error"]
