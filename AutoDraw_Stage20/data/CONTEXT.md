# Палитры, профили и данные

Вход в код — [browser_palette.json](palettes/browser_palette.json). Палитра и профили входят в подготовку и калибровку. Снимки, runtime и результаты принадлежат своим сессиям.

## Связи

В базе c4a72ee — 128 цветов. Исследования color32 требуют прежней палитры и своего Git blob SHA. Не менять текущий профиль для воспроизведения. Не открывать BLIND и не перезаписывать raw. См. [CONFIGURATION_AND_DATA.md](../docs/CONFIGURATION_AND_DATA.md). Для обратных зависимостей используй [карту](../docs/icm/architecture/CONTEXT.md) и сверяй кандидатов по исходникам.

## Check

Профильная проверка — [test_palette_profiles.py](../source/preparation/tests/test_palette_profiles.py). Перед запуском сверить разрешения и среду. В отчёте привязать результат к SHA и входам. Вернуться к [выбору маршрута](../docs/icm/CONTEXT.md).
