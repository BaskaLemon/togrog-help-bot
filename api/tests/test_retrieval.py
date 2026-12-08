import pytest
from eval_questions import EVAL_SET, OFF_TOPIC

from helpbot.answer import is_confident
from helpbot.retrieval import Bm25Index, tokenize


@pytest.mark.parametrize(
    ("text", "tokens"),
    [
        ("How much does it cost?", ["much", "fee"]),
        ("my account is FROZEN", ["account", "freez"]),
        ("topping up", ["top", "up"]),
        ("Өдөрт хэдэн төгрөг", ["өдөрт", "хэдэн", "төгрөг"]),
        ("what's", []),
    ],
)
def test_tokenize(text: str, tokens: list[str]) -> None:
    assert tokenize(text) == tokens


def test_search_quality_on_the_evaluation_set(index: Bm25Index) -> None:
    """Guards against regressions: change the tokenizer, synonyms or weights and this tells you."""
    top1 = sum(1 for q, heading in EVAL_SET if index.search(q, 1)[0].passage.heading == heading)
    top3 = sum(1 for q, heading in EVAL_SET if heading in [h.passage.heading for h in index.search(q, 3)])
    assert top1 / len(EVAL_SET) >= 0.85, f"top-1 accuracy {top1}/{len(EVAL_SET)}"
    assert top3 / len(EVAL_SET) >= 0.95, f"top-3 accuracy {top3}/{len(EVAL_SET)}"


@pytest.mark.parametrize(("question", "_heading"), EVAL_SET)
def test_answers_every_real_question(index: Bm25Index, question: str, _heading: str) -> None:
    assert is_confident(index.search(question, 3), min_score=2.0)


@pytest.mark.parametrize("question", OFF_TOPIC)
def test_declines_off_topic_questions(index: Bm25Index, question: str) -> None:
    assert not is_confident(index.search(question, 3), min_score=2.0)


def test_ranks_by_score_and_respects_k(index: Bm25Index) -> None:
    hits = index.search("daily limit top-up limit", 2)
    assert len(hits) == 2
    assert hits[0].score >= hits[1].score
