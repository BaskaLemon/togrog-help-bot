from conftest import FakeWriter
from fastapi.testclient import TestClient


def test_health_reports_quoted_mode_without_a_key(client: TestClient) -> None:
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["mode"] == "quoted"
    assert body["passages"] > 15


def test_quotes_the_matching_help_section(client: TestClient) -> None:
    res = client.post("/ask", json={"question": "How much can I send per day?"})
    assert res.status_code == 200
    body = res.json()
    assert body["mode"] == "quoted"
    assert "5,000,000 ₮" in body["answer"]
    assert body["sources"][0]["heading"] == "Daily transfer limit"


def test_says_it_does_not_know_instead_of_guessing(client: TestClient) -> None:
    body = client.post("/ask", json={"question": "What's the weather in Paris?"}).json()
    assert body["mode"] == "not_found"
    assert "support@togrog.mn" in body["answer"]
    assert body["sources"] == []


def test_answers_in_mongolian_when_asked_in_mongolian(client: TestClient) -> None:
    found = client.post("/ask", json={"question": "Өдөрт хэдэн төгрөг шилжүүлэх вэ"}).json()
    assert "5,000,000 ₮" in found["answer"]
    missing = client.post("/ask", json={"question": "Цаг агаар ямар байна"}).json()
    assert missing["mode"] == "not_found"
    assert missing["answer"].startswith("Уучлаарай")


def test_validates_the_question(client: TestClient) -> None:
    assert client.post("/ask", json={"question": ""}).status_code == 422
    assert client.post("/ask", json={"question": "x" * 501}).status_code == 422
    assert client.post("/ask", json={}).status_code == 422


def test_lists_topics(client: TestClient) -> None:
    topics = client.get("/topics").json()
    assert {"article": "Limits", "heading": "Daily transfer limit"} in topics


def test_generated_answer_uses_only_retrieved_passages(llm_client: TestClient, writer: FakeWriter) -> None:
    body = llm_client.post("/ask", json={"question": "How much can I send per day?"}).json()

    assert body["mode"] == "generated"
    assert body["answer"] == "You can send up to 5,000,000 ₮ a day [1]."
    system, prompt = writer.calls[0]
    assert "Use only the numbered help passages" in system
    assert "[1] Limits - Daily transfer limit" in prompt
    assert "How much can I send per day?" in prompt
    # Every passage the model saw is returned as a source the UI can show.
    assert body["sources"][0]["heading"] == "Daily transfer limit"


def test_does_not_call_the_model_for_off_topic_questions(llm_client: TestClient, writer: FakeWriter) -> None:
    body = llm_client.post("/ask", json={"question": "write me a poem about horses"}).json()
    assert body["mode"] == "not_found"
    assert writer.calls == []


def test_falls_back_to_quoting_when_the_model_fails() -> None:
    from helpbot.config import Settings
    from helpbot.main import create_app

    failing = FakeWriter(fail=True)
    with TestClient(create_app(Settings(anthropic_api_key=None), writer=failing)) as c:
        body = c.post("/ask", json={"question": "are there any fees"}).json()
    assert body["mode"] == "quoted"
    assert "free" in body["answer"].lower()
