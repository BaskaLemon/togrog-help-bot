import pytest
from fastapi.testclient import TestClient

from helpbot.chunking import load_passages
from helpbot.config import DEFAULT_CONTENT, Settings
from helpbot.main import create_app
from helpbot.retrieval import Bm25Index


@pytest.fixture(scope="session")
def index() -> Bm25Index:
    return Bm25Index(load_passages(DEFAULT_CONTENT))


class FakeWriter:
    """Stands in for Claude: records what it was asked and returns a canned reply."""

    def __init__(self, reply: str = "You can send up to 5,000,000 ₮ a day [1].", fail: bool = False) -> None:
        self.reply, self.fail = reply, fail
        self.calls: list[tuple[str, str]] = []

    async def write(self, system: str, prompt: str) -> str:
        self.calls.append((system, prompt))
        if self.fail:
            raise RuntimeError("model unavailable")
        return self.reply


@pytest.fixture
def client():
    with TestClient(create_app(Settings(anthropic_api_key=None))) as c:
        yield c


@pytest.fixture
def writer() -> FakeWriter:
    return FakeWriter()


@pytest.fixture
def llm_client(writer: FakeWriter):
    with TestClient(create_app(Settings(anthropic_api_key=None), writer=writer)) as c:
        yield c
