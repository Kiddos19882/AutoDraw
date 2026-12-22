# Сборка Windows

Вход в код — [build_windows.py](../../../build_windows.py). Проверь build_windows.bat и requirements-build.txt. run_pyinstaller упаковывает приложение, copy_source_user_data работает с данными сборки.

## Связи

Проверь staging, пути frozen и сохранность пользовательских профилей. После сборки используй smoke_test_portable.py в подходящей Windows-среде. См. [DEVELOPMENT.md](../../DEVELOPMENT.md). Для обратных зависимостей используй [карту](../architecture/CONTEXT.md) и сверяй кандидатов по исходникам.

## Check

Профильная проверка — [test_build_helpers.py](../../../tests/test_build_helpers.py). Перед запуском сверить разрешения и среду. В отчёте привязать результат к SHA и входам. Вернуться к [выбору маршрута](../CONTEXT.md).
