# Модель DrawingPlan

Вход в код — [drawing_plan.py](drawing_plan.py). Point → Stroke → DrawingPlan. width, height и strokes относятся к локальному холсту. Проверь validate_bounds и round trip save/load, from_dict/to_dict.

## Связи

Потребители — обе ветки models, планировщики и Stage6. Длину, pen-up и estimated_move_calls не приравнивать к игровому расходу. См. [DATA_FORMATS_AND_MODELS.md](../docs/DATA_FORMATS_AND_MODELS.md). Для обратных зависимостей используй [карту](../docs/icm/architecture/CONTEXT.md) и сверяй кандидатов по исходникам.

## Check

Профильная проверка — [test_drawing_plan.py](../source/executor/tests/test_drawing_plan.py). Перед запуском сверить разрешения и среду. В отчёте привязать результат к SHA и входам. Вернуться к [выбору маршрута](../docs/icm/CONTEXT.md).
