# Приложение и интерфейс

Вход в код — [integrated_app.py](integrated_app.py). launcher.py вызывает main. AutoDrawUnifiedApp связывает вкладки Tk, configure_environment задаёт общий каталог данных. План из подготовки передаётся через write_validated_execution_plan с проверкой перед публикацией.

## Связи

Следи за обратными вызовами выбора области, передачей плана в Stage6, отличиями source и frozen. Не передавать невалидный план. См. [UI_INTEGRATION_MAP.md](docs/UI_INTEGRATION_MAP.md). Для обратных зависимостей используй [карту](docs/icm/architecture/CONTEXT.md) и сверяй кандидатов по исходникам.

## Check

Профильная проверка — [test_unified_app.py](tests/test_unified_app.py). Перед запуском сверить разрешения и среду. В отчёте привязать результат к SHA и входам. Вернуться к [выбору маршрута](docs/icm/CONTEXT.md).
