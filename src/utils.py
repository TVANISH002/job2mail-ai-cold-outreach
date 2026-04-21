from __future__ import annotations

from typing import Iterable


def bullet_list(items: Iterable[str]) -> str:
    items = [item for item in items if item]
    return "\n".join(f"- {item}" for item in items)
