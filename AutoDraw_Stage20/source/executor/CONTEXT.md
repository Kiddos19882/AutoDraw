# Исполнитель Stage6

Вход в код — [stage6_execute_plan.py](stage6_execute_plan.py). Stage6App загружает план, TargetArea задаёт область. Для мыши смотри drawing/mouse_executor.py, для преобразования drawing/plan_transform.py. Результат — выполнение и диагностика.

## Связи

Проверяй калибровку, выход за границы, остановку, слияние точек и удержание кнопки. Неизвестная калибровка блокирует запуск. Перед вводом проверь контекст live. См. [EXECUTOR_API_REFERENCE.md](../../docs/EXECUTOR_API_REFERENCE.md). Для обратных зависимостей используй [карту](../../docs/icm/architecture/CONTEXT.md) и сверяй кандидатов по исходникам.

## Check

Профильная проверка — [test_execution_hardening.py](tests/test_execution_hardening.py). Перед запуском сверить разрешения и среду. В отчёте привязать результат к SHA и входам. Вернуться к [выбору маршрута](../../docs/icm/CONTEXT.md).
