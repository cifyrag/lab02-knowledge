# kb-agent

Агент ЛР 1, у якого середовищем стала база знань Obsidian, проіндексована в Chroma (ЛР 2, варіант 9).

    cp .env.example .env               # OBSIDIAN_VAULT і GEMINI_API_KEY
    uv run python -m kb.check_vault    # перевірка формату нотаток
    uv run python -m kb.indexer        # інкрементна індексація
    uv run python -m eval.eval_retrieval -k 4
    uv run python main.py "питання"    # --mode oneshot / --mode rag
    uv run python -m eval.citations traces/<файл>.json
    uv run pytest -q

## Перевірка комплекту

Запускайте команди з kb-agent. Сховище ../kb-vault входить до архіву.
Для перевірки без API виконайте `uv run --frozen pytest -q`.
Для перевірки нотаток без .env виконайте
`OBSIDIAN_VAULT=../kb-vault uv run --frozen python -m kb.check_vault`.
Поріг 0,375 налаштований для початкової моделі та набору даних.
