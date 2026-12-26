import pytest

from kb.chunker import chunk_note, split_sections
from kb.vault import iter_notes, parse_note, resolve_note_path


def test_properties_and_links_are_read(vault):
    note = parse_note(vault, vault / "Фрукти" / "Яблуко.md")
    assert note.tags == ["фрукти", "сад"]
    assert note.aliases == ["Apple"]
    assert note.links == ["Груша"]
    assert note.properties["source"] == "Тестові дані"


def test_service_folders_and_templates_are_skipped(vault):
    paths = {n.path for n in iter_notes(vault)}
    assert paths == {"Фрукти/Яблуко.md", "Фрукти/Груша.md", "Овочі/Морква.md", "Овочі/Цибуля.md"}


@pytest.mark.parametrize("name", ["../../etc/passwd", "/etc/passwd", "Фрукти/../../secret",
                                  "_templates/Нотатка", ".obsidian/app.json"])
def test_path_outside_vault_is_rejected(vault, name):
    with pytest.raises(ValueError):
        resolve_note_path(vault, name)


def test_note_is_found_by_title(vault):
    assert resolve_note_path(vault, "[[Морква#Збирання моркви]]").name == "Морква.md"


def test_split_by_headings(vault):
    note = parse_note(vault, vault / "Фрукти" / "Яблуко.md")
    headings = [h for h, _ in split_sections(note.body)]
    assert headings == ["Яблуко", "Яблуко > Сорти яблук", "Яблуко > Зберігання яблук"]
    chunks = chunk_note(note)
    assert [c.id for c in chunks] == [f"Фрукти/Яблуко.md::{i}" for i in range(3)]
    assert "[[" not in chunks[1].embed_text and "Нотатка: Яблуко" in chunks[1].embed_text


def test_long_section_is_split_on_paragraphs(vault):
    note = parse_note(vault, vault / "Фрукти" / "Груша.md")
    note.body = "# Груша\n\n" + "\n\n".join(["Абзац про грушу. " * 20] * 4)
    chunks = chunk_note(note, max_chars=400)
    assert len(chunks) > 1 and all(len(c.text) <= 400 for c in chunks)
