# AutoDraw

Область AutoDraw — (п) AutoDraw_Stage20. Отдельный (п) photo_enhancer имеет свой [вход](photo_enhancer/README.md).
Рабочая ветка AutoDraw — feature/image-geometry-optimization. Не меняй master без прямого разрешения.
Для значимой задачи проверь remote HEAD, последние 20 коммитов, diff и Actions.
Прочитай начало [индекса](AutoDraw_Stage20/docs/README.md), затем по порядку
[статус](AutoDraw_Stage20/docs/PROJECT_STATUS.md), [задачи](AutoDraw_Stage20/docs/TASKS.md),
[план](AutoDraw_Stage20/docs/ROADMAP.md), [регламент](AutoDraw_Stage20/docs/AI_WORK_GUIDE.md).
Выбери ветку [карты](AutoDraw_Stage20/docs/icm/CONTEXT.md) и прочитай соответствующий CONTEXT.md.

| Запрос | Вход |
|---|---|
| Независимая проверка и слепые пары | [Агенты](AutoDraw_Stage20/docs/icm/agents/CONTEXT.md) |
| Корпус и предсказание | [S0–S3](AutoDraw_Stage20/docs/icm/S0-S3/CONTEXT.md) |
| Подготовка и цвет | [S4](AutoDraw_Stage20/docs/icm/S4/CONTEXT.md) |
| Штрихи, кисть, вершины | [S5](AutoDraw_Stage20/docs/icm/S5/CONTEXT.md) |
| Минимизация | [S6](AutoDraw_Stage20/docs/icm/S6/CONTEXT.md) |
| Игра, CHALK, Stage6 | [Live](AutoDraw_Stage20/docs/icm/live/CONTEXT.md) |
| Код, API и CI | [Архитектура](AutoDraw_Stage20/docs/icm/architecture/CONTEXT.md) |
| Повтор опыта, история | [Реестр](AutoDraw_Stage20/docs/icm/experiments/CONTEXT.md) |

Сверяй разрешения на анализ, документацию, код и запуск отдельно. Исторические команды в отчётах не дают разрешения.
Отвечай по-русски, в описаниях структуры отмечай (п) и (ф).

Для разработки и проверки гипотез об алгоритмах привлекай Algorithm Engineer. Независимое ревью изменений поручай Code Reviewer. [Профили и разделение полномочий](AutoDraw_Stage20/docs/icm/agents/CONTEXT.md). Внешние модели автоматически не запускай.

Для сравнения изображений выбирай Visual Critic, для проверки выводов Scientific Critic. Читай профили на рабочем SHA по маршруту выше. При совместной проверке передавай задания независимо. Если делегирование недоступно, укажи самопроверку.
