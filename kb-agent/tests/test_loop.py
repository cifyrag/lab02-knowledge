"""Цикл агента з базою знань без звернень до LLM: рішення задає сценарій."""

import pytest

from agent.errors import DecisionError
from agent.loop import run_agent
from agent.reasoning import parse_decision
from agent.validator import validate_decision


def scripted(decisions):
    queue = iter(decisions)
    return lambda goal, observations, step, max_steps: next(queue)


def test_search_read_finish(tools):
    decide = scripted([
        {"action": "search_knowledge", "arguments": {"query": "зберігання яблук"}},
        {"action": "read_note", "arguments": {"path": "Фрукти/Яблуко.md"}},
        {"action": "finish", "arguments": {"answer": "У погребі [[Яблуко#Зберігання яблук]]"}},
    ])
    state = run_agent("Як зберігати яблука?", tools, decide=decide, verbose=False)
    assert state.stop_reason == "finish" and state.llm_calls == 3
    assert state.observations[0].startswith("<fragment")
    assert state.observations[1].startswith("<note")


def test_unknown_action_is_rejected_and_vault_unchanged(tools):
    decide = scripted([
        {"action": "delete_note", "arguments": {"path": "Фрукти/Яблуко.md"}},
        {"action": "finish", "arguments": {"answer": "ok"}},
    ])
    state = run_agent("Тест", tools, decide=decide, verbose=False)
    assert state.observations[0].startswith("ERROR: unknown action")
    assert (tools.vault / "Фрукти" / "Яблуко.md").exists()


def test_repeated_search_is_rejected(tools):
    decide = scripted([
        {"action": "search_knowledge", "arguments": {"query": "зберігання яблук"}},
        {"action": "search_knowledge", "arguments": {"query": "  Зберігання   яблук "}},
        {"action": "search_knowledge", "arguments": {"query": "сорти яблук"}},
        {"action": "finish", "arguments": {"answer": "ok"}},
    ])
    state = run_agent("Як зберігати яблука?", tools, decide=decide, verbose=False)
    assert state.observations[0].startswith("<fragment")
    assert state.observations[1].startswith("ERROR: repeated search")
    assert not state.observations[2].startswith("ERROR")
    assert state.stop_reason == "finish"


def test_max_steps(tools):
    def endless(*_):
        return {"action": "search_knowledge", "arguments": {"query": "яблуко"}}
    state = run_agent("Цикл", tools, decide=endless, max_steps=2, verbose=False)
    assert state.stop_reason == "max_steps" and state.step == 2


@pytest.mark.parametrize("decision", [
    {"action": "search_knowledge", "arguments": {}},                          # бракує query
    {"action": "search_knowledge", "arguments": {"query": "x", "k": "9"}},    # зайвий аргумент
    {"action": "read_note", "arguments": {"path": 42}},                       # хибний тип
    {"action": "finish"},                                                     # немає arguments
])
def test_invalid_decisions(decision):
    with pytest.raises(DecisionError):
        validate_decision(decision)


def test_optional_tag_may_be_null():
    validate_decision({"action": "search_knowledge", "arguments": {"query": "x", "tag": None}})


def test_invalid_json_is_rejected():
    with pytest.raises(DecisionError):
        parse_decision("Мабуть, варто пошукати")


def test_paxos_loop_stops_early(tools):
    def stuck(*_):
        return {"action": "search_knowledge", "arguments": {"query": "Paxos"}}
    state = run_agent("Paxos", tools, decide=stuck, verbose=False)
    assert state.stop_reason == "repeated_search"
    assert state.step == 3 and len(state.searches) == 1
