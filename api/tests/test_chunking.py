from pathlib import Path

import pytest

from helpbot.chunking import load_passages, split_article

ARTICLE = """# Limits

Intro text that belongs to no section.

## Daily limit
You can send **5,000,000 ₮** a day. See [the app](https://example.com).

## Empty section

## Top-ups
Up to `1,000,000 ₮`.
"""


def test_one_passage_per_section_with_markdown_stripped() -> None:
    passages = split_article(ARTICLE, "limits.md")
    assert [p.heading for p in passages] == ["Daily limit", "Top-ups"]
    assert passages[0].article == "Limits"
    assert passages[0].text == "You can send 5,000,000 ₮ a day. See the app."
    assert passages[1].text == "Up to 1,000,000 ₮."
    assert passages[0].id == "limits#0"


def test_loads_every_article_in_the_content_folder() -> None:
    from helpbot.config import DEFAULT_CONTENT

    passages = load_passages(DEFAULT_CONTENT)
    assert {p.source for p in passages} >= {"limits.md", "sending-money.md", "mongolian.md"}
    assert all(p.text for p in passages)


def test_refuses_an_empty_content_folder(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="No help articles"):
        load_passages(tmp_path)
