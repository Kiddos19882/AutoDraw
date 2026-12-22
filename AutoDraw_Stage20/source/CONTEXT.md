# Границы подготовки и исполнения

Вход в код — [integrated_app.py](../integrated_app.py). ensure_import_paths добавляет preparation и executor. В обычном чистом процессе preparation ищется первым. Проверяй уже загруженные модули при одинаковых именах.

## Связи

Два адаптера models экспортируют общий DrawingPlan. Для вклада в форму плана меняй каноническую модель и сверяй обе стороны. См. [drawing_plan.py](../geometry_models/drawing_plan.py). Для обратных зависимостей используй [карту](../docs/icm/architecture/CONTEXT.md) и сверяй кандидатов по исходникам.

## Check

Профильная проверка — [test_import_resolution_diagnostics.py](../tests/test_import_resolution_diagnostics.py). Перед запуском сверить разрешения и среду. В отчёте привязать результат к SHA и входам. Вернуться к [выбору маршрута](../docs/icm/CONTEXT.md).
