# Игра и CHALK

Вход — отдельное разрешение, идентичность плана, [Stage6](../../EXECUTOR_API_REFERENCE.md), [Monitor и Bridge](../../GAME_MONITOR_BRIDGE_REFERENCE.md).
Выход — run/session ID, журнал штрихов, исходные pre/post, PNG до и после, данные калибровки и остановок.

## Check

При неизвестной или устаревшей калибровке не запускать. Различать logical, CSS client, desktop и PNG. Для одной проверенной сессии CHALK = post.pointCount − pre.pointCount. При разрыве привязки расход UNKNOWN. Не выводить E4 из CI или числа вершин. E5 требует независимой сверки.
