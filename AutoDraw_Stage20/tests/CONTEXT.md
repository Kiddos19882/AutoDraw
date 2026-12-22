# Тесты и воспроизведение

Вход в код — [run_all_tests.py](../run_all_tests.py). Сопоставь изменение с unit, native и CI. Для воспроизведения читай конкретный runner и его frozen protocol, включая входы и dev/holdout.

## Связи

Разделяй автономные контракты, Windows, браузер и live. Скрипты run_* могут требовать внешнего окружения и записывать данные. См. [TESTS_AND_CI_MAP.md](../docs/TESTS_AND_CI_MAP.md). Для обратных зависимостей используй [карту](../docs/icm/architecture/CONTEXT.md) и сверяй кандидатов по исходникам.

## Check

Профильная проверка — [test_test_runner.py](test_test_runner.py). Перед запуском сверить разрешения и среду. В отчёте привязать результат к SHA и входам. Вернуться к [выбору маршрута](../docs/icm/CONTEXT.md).
