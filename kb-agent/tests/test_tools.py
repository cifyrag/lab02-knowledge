from kb.check_vault import check_vault
from kb.tools import KnowledgeTools


def test_search_returns_fragments_with_sources(tools):
    result = tools.search_knowledge("сорти яблук Антонівка")
    assert result.startswith("<fragment")
    assert 'source="[[Яблуко#Сорти яблук]]"' in result


def test_threshold_gives_not_found(tools):
    strict = KnowledgeTools(tools.store, tools.vault, max_distance=0.01)
    assert strict.search_knowledge("рецепт борщу").startswith("NOT_FOUND")


def test_read_note_and_errors(tools):
    assert 'path="Овочі/Цибуля.md"' in tools.read_note("Цибуля")
    assert tools.read_note("Неіснуюча").startswith("NOT_FOUND")
    assert tools.read_note("../../.ssh/id_rsa").startswith("ERROR")


def test_check_vault_reports_problems(vault):
    (vault / "Фрукти" / "Слива.md").write_text("# Слива\n\nБез властивостей.\n", encoding="utf-8")
    problems, stats = check_vault(vault)
    assert stats == {"notes": 5, "folders": 2}
    assert any("Слива.md: ізольована нотатка" in p for p in problems)
    assert any("Слива.md: немає властивості 'source'" in p for p in problems)


def test_section_with_greater_than_sign_is_kept(vault, store):
    from kb.indexer import index_vault
    note = vault / "Овочі" / "Цибуля.md"
    note.write_text(note.read_text(encoding="utf-8") + "\n## Коли R + W > N для цибулі?\n\nЦибулі більше, ніж моркви.\n",
                    encoding="utf-8")
    index_vault(vault, store)
    result = KnowledgeTools(store, vault, top_k=3, max_distance=0.95).search_knowledge("R + W > N цибуля")
    assert 'source="[[Цибуля#Коли R + W > N для цибулі?]]"' in result


def test_dynamo_query_with_real_notes(store):
    from pathlib import Path
    from kb.indexer import index_vault
    root = Path(__file__).resolve().parents[2] / "kb-vault"
    index_vault(root, store)
    result = KnowledgeTools(store, root, top_k=80, max_distance=2).search_knowledge(
        "Яка типова конфігурація N, R, W у Dynamo?"
    )
    assert "[[Кворуми#Що дає умова R + W > N?]]" in result
