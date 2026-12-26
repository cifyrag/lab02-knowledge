"""Спільні фікстури: маленьке тестове сховище і Chroma в тимчасовому каталозі.

Нотатки тестового сховища - штучні дані на нейтральну тему, а не база знань.
"""

from pathlib import Path

import chromadb
import pytest

from kb.embedder import HashEmbedder
from kb.indexer import index_vault
from kb.store import KnowledgeStore
from kb.tools import KnowledgeTools

NOTES = {
    "Фрукти/Яблуко.md": """---
tags: [фрукти, сад]
aliases: [Apple]
source: "Тестові дані"
updated: 2026-11-26
---
# Яблуко

Яблуко росте на яблуні і дозріває восени.

## Сорти яблук

Сорт Антонівка має кислий смак, сорт Голден солодкий. Див. [[Груша]].

## Зберігання яблук

Яблука зберігають у прохолодному погребі до весни.
""",
    "Фрукти/Груша.md": """---
tags: [фрукти]
source: "Тестові дані"
updated: 2026-11-26
---
# Груша

Груша росте на груші і дозріває наприкінці літа.

## Сорти груш

Сорт Конференція має видовжену форму. Порівняйте з [[Яблуко|яблуком]].

## Зберігання груш

Груші зберігають коротше, ніж яблука.
""",
    "Овочі/Морква.md": """---
tags: [овочі, город]
source: "Тестові дані"
updated: 2026-11-26
---
# Морква

Морква є коренеплодом, її сіють навесні.

## Вирощування моркви

Моркву сіють рядками на пухкому ґрунті. Поруч часто садять [[Цибуля|цибулю]].

## Збирання моркви

Моркву збирають восени перед заморозками.
""",
    "Овочі/Цибуля.md": """---
tags: [овочі, город]
source: "Тестові дані"
updated: 2026-11-26
---
# Цибуля

Цибуля відлякує шкідників моркви.

## Вирощування цибулі

Цибулю садять сівком ранньою весною поруч із [[Морква|морквою]].

## Зберігання цибулі

Цибулю сушать і зберігають у сухому приміщенні.
""",
    "_templates/Нотатка.md": "---\ntags: []\n---\n# {{title}}\n",
    ".obsidian/app.json": "{}",
}


@pytest.fixture
def vault(tmp_path) -> Path:
    root = tmp_path / "vault"
    for rel, text in NOTES.items():
        file = root / rel
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
    return root


@pytest.fixture
def store(tmp_path) -> KnowledgeStore:
    client = chromadb.PersistentClient(path=str(tmp_path / "chroma"))
    return KnowledgeStore(HashEmbedder(), "test_kb", client=client)


@pytest.fixture
def tools(vault, store) -> KnowledgeTools:
    index_vault(vault, store)
    return KnowledgeTools(store, vault, top_k=3, max_distance=0.95)
