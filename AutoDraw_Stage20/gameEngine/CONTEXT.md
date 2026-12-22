# Сохранённый движок Egret

Вход в код — [manifest.json](manifest.json). Порядок bundle задан manifest. Сопоставь хеши с протоколом конкретного опыта. BoardPane и координаты проверяются в native стенде.

## Связи

Bundle хранить неизменными. Симуляция E3 не даёт E4. Для переноса проверяй фактическую версию и пустую доску. См. [GAME_ENGINE_DRAWING_BOARD_ARCHITECTURE.md](../docs/GAME_ENGINE_DRAWING_BOARD_ARCHITECTURE.md). Для обратных зависимостей используй [карту](../docs/icm/architecture/CONTEXT.md) и сверяй кандидатов по исходникам.

## Check

Профильная проверка — [test_egret_firefox_pin.py](../tests/test_egret_firefox_pin.py). Перед запуском сверить разрешения и среду. В отчёте привязать результат к SHA и входам. Вернуться к [выбору маршрута](../docs/icm/CONTEXT.md).
