# Игра и CHALK

Вход — отдельное разрешение, идентичность плана, [Stage6](../../EXECUTOR_API_REFERENCE.md), [Monitor и Bridge](../../GAME_MONITOR_BRIDGE_REFERENCE.md).
Выход — run/session ID, журнал штрихов, исходные pre/post, PNG до и после, данные калибровки и остановок.

## Check

При неизвестной или устаревшей калибровке не запускать. Различать logical, CSS client, desktop и PNG. Для одной проверенной сессии CHALK = post.pointCount − pre.pointCount. При разрыве привязки расход UNKNOWN. Не выводить E4 из CI или числа вершин. E5 требует независимой сверки.

## UI-02 · Общие службы

[BridgeSession и подтверждение Monitor](../../../source/preparation/monitor_session.py) отделяют запуск процесса от фактической готовности. [Диалоги Tk](../../../source/preparation/monitor_controls.py) используют один экземпляр для тестов кисти и FILL-001. [CalibrationService](../../../source/preparation/brush_calibration.py) хранит рабочий профиль и проверяет экран при чтении. [Контракты служб](../../../source/preparation/tests/test_ui02_services.py) проверяются без ввода в игру. Firefox worker и запуск Stage6 остаются на прежнем маршруте.
