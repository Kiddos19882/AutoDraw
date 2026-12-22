# Инструменты сопровождения

Вход в код — [check_icm.py](check_icm.py). От корня запускай python AutoDraw_Stage20/tools/check_icm.py. Markdown, реестр API и потребители проверяются через check_markdown_docs.py с --find и --usage.

## Связи

Входы — Git и читаемые исходники, выходы — отчёты. Запускай из чистой копии полной ветки. Отдельно проверяй предупреждения истории. См. [check_markdown_docs.py](check_markdown_docs.py). Для обратных зависимостей используй [карту](../docs/icm/architecture/CONTEXT.md) и сверяй кандидатов по исходникам.

## Check

Профильная проверка — [test_check_icm.py](tests/test_check_icm.py). Перед запуском сверить разрешения и среду. В отчёте привязать результат к SHA и входам. Вернуться к [выбору маршрута](../docs/icm/CONTEXT.md).
