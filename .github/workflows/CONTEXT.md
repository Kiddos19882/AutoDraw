# GitHub Actions

Вход в код — [docs-integrity.yml](docs-integrity.yml). Проверяй event, paths, runs-on, concurrency, обязательные шаги и доступность артефактов. Определение workflow не равно завершённому run.

## Связи

На c4a72ee изменение .gitattributes активировало старые color32. Не отключать проверки и не ослаблять frozen-контракты ради зелёного статуса. См. [TESTS_AND_CI_MAP.md](../../AutoDraw_Stage20/docs/TESTS_AND_CI_MAP.md). Для обратных зависимостей используй [карту](../../AutoDraw_Stage20/docs/icm/architecture/CONTEXT.md) и сверяй кандидатов по исходникам.

## Check

Профильная проверка — [test_check_markdown_docs.py](../../AutoDraw_Stage20/tools/tests/test_check_markdown_docs.py). Перед запуском сверить разрешения и среду. В отчёте привязать результат к SHA и входам. Вернуться к [выбору маршрута](../../AutoDraw_Stage20/docs/icm/CONTEXT.md).
