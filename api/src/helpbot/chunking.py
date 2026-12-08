"""Splits Markdown help articles into one passage per `##` section."""

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Passage:
    id: str
    article: str
    heading: str
    text: str
    source: str


def _clean(markdown: str) -> str:
    text = re.sub(r"`([^`]*)`", r"\1", markdown)
    text = re.sub(r"\*\*([^*]+)\*\*|\*([^*]+)\*", lambda m: m.group(1) or m.group(2), text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def split_article(markdown: str, source: str) -> list[Passage]:
    title_match = re.search(r"^#\s+(.+)$", markdown, flags=re.MULTILINE)
    article = title_match.group(1).strip() if title_match else Path(source).stem
    passages: list[Passage] = []
    # Each "## Heading" starts a passage that runs until the next one.
    for index, block in enumerate(re.split(r"^##\s+", markdown, flags=re.MULTILINE)[1:]):
        heading, _, body = block.partition("\n")
        text = _clean(body)
        if text:
            passages.append(
                Passage(
                    id=f"{Path(source).stem}#{index}",
                    article=article,
                    heading=heading.strip(),
                    text=text,
                    source=source,
                )
            )
    return passages


def load_passages(directory: Path) -> list[Passage]:
    passages: list[Passage] = []
    for path in sorted(directory.glob("*.md")):
        passages.extend(split_article(path.read_text(encoding="utf-8"), path.name))
    if not passages:
        raise ValueError(f"No help articles found in {directory}")
    return passages
