# Подготовка и планировщики

Вход в код — [stage13_workbench.py](stage13_workbench.py). Из исходного изображения, профиля и палитры получаются параметры разбиения и план. Для штрихов начни с brush_planner.py, для цветного плана — geometry_color_plan.py и color_scanline.py.

## Связи

Проверь единицы координат, порядок, палитру, соответствие Stage6 и обработку пустых масок. Не смешивай исследовательские engine001_* с общими настройками. См. [PREPARATION_API_REFERENCE.md](../../docs/PREPARATION_API_REFERENCE.md). Для обратных зависимостей используй [карту](../../docs/icm/architecture/CONTEXT.md) и сверяй кандидатов по исходникам.

## Check

Профильная проверка — [test_brush_planner.py](tests/test_brush_planner.py). Перед запуском сверить разрешения и среду. В отчёте привязать результат к SHA и входам. Вернуться к [выбору маршрута](../../docs/icm/CONTEXT.md).
