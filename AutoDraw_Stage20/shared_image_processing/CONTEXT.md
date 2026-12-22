# Обработка изображений

Вход в код — [pipeline.py](pipeline.py). load_rgb_image, fit_to_canvas и process_image переводят входные пиксели и ProcessingSettings в ProcessingResult. Режимы contain, cover и stretch имеют разную геометрию.

## Связи

Сверь crop, размеры, маску и обе совместимые точки импорта. Не переносить пиксели в CSS без преобразования. См. [pipeline.py](../source/preparation/image_processing/pipeline.py). Для обратных зависимостей используй [карту](../docs/icm/architecture/CONTEXT.md) и сверяй кандидатов по исходникам.

## Check

Профильная проверка — [test_image_processing.py](../source/executor/tests/test_image_processing.py). Перед запуском сверить разрешения и среду. В отчёте привязать результат к SHA и входам. Вернуться к [выбору маршрута](../docs/icm/CONTEXT.md).
