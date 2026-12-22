# Game Monitor и Bridge

Вход в код — [game_monitor_bridge_server.py](game_monitor_bridge_server.py). game_monitor.js наблюдает доску. game_monitor_bridge.js соединяется с локальным WebSocket. RunRecorder связывает записи с запуском.

## Связи

Проверяй origin, токен, session/run и отпечаток геометрии. Не переносить токены из сессий в отчёты. Разрыв привязки делает расход UNKNOWN. См. [GAME_MONITOR_BRIDGE_REFERENCE.md](../../docs/GAME_MONITOR_BRIDGE_REFERENCE.md). Для обратных зависимостей используй [карту](../../docs/icm/architecture/CONTEXT.md) и сверяй кандидатов по исходникам.

## Check

Профильная проверка — [test_game_monitor_bridge_server.py](tests/test_game_monitor_bridge_server.py). Перед запуском сверить разрешения и среду. В отчёте привязать результат к SHA и входам. Вернуться к [выбору маршрута](../../docs/icm/CONTEXT.md).
