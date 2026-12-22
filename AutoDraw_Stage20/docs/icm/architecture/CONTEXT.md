# Изменение компонентов

Вход — [архитектура](../../ARCHITECTURE.md), [зависимости](../../DEPENDENCY_MAP.md), [каталог](../../COMPONENT_CATALOG.md), [инварианты](../../ENGINEERING_INVARIANTS.md), [карта CI](../../TESTS_AND_CI_MAP.md).
Найди реализацию и потребителей через check_markdown_docs.py с --find и --usage. Проверь динамические вызовы вручную.
Выход — минимальный diff и связанные проверки.

## Check

Сверь контракты preparation, planners, Stage6, Monitor и Bridge. Просмотри обязательные jobs на одном SHA и укажи границы доказательств.
