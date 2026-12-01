# Декларация использования ИИ

## PR01

- Использован ИИ: да (`ai_used: true` в отчёте этой ПР).
- Модель и версия: Claude Sonnet 5.5; Claude Opus 5.5.
- Среда или интерфейс агента: Claude (веб-чат); Claude Code (расширение VS Code).
- Затронутые компоненты: `evidence/pr01/graph.md`, `evidence/pr01/report.json`, `evidence/pr01/README.md`, `AI_USAGE.md`.
- Характер помощи: оформление отчёта и заготовок JSON/Markdown по выводам моих команд (веб-чат); приведение `report.json` и `AI_USAGE.md` к шаблонам course kit (Claude Code).
- Как результат был проверен независимо: все команды выполнены мной на своём ноутбуке; тексты сверены с реальными выводами мной; структура evidence проверена `python3 .course-kit/v1/tools/check_practice.py PR01 --submission .`.

Полные чаты и личные промпты не прикладываются.

## PR01

- Использован ИИ: да (`ai_used: true` в отчёте этой ПР).
- Модель и версия: Claude Sonnet 5.5; Claude Opus 5.5.
- Среда или интерфейс агента: Claude (веб-чат); Claude Code (расширение VS Code).
- Характер помощи: объяснение смысла команд и заполнение report.json

## PR03

- Использован ИИ: да (`ai_used: true` в отчёте этой ПР).
- Модель и версия: DeepSeek.
- Среда или интерфейс агента: DeepSeek (веб-чат).
- Затронутые компоненты: `evidence/pr03/demo.md`, `submission.json` (отчёт PR03), `AI_USAGE.md`.
- Характер помощи: объяснение команд и терминов ROS 2 (`ros2 pkg create`, `colcon build`, `colcon test`, `ros2 topic info`, `ros2 topic hz`, `-r cmd_vel:=...`, роли `init`/`spin`/`callback`/`Ctrl+C`); помощь в заполнении `demo.md` и JSON-отчёта по выводам моих команд.
- Как результат был проверен независимо: все команды (`colcon build`, `colcon test`, `ros2 run turtlesim`, `ros2 run patrol`, `ros2 topic info`, `ros2 topic hz`) выполнены мной на своём ноутбуке; тексты `demo.md` и JSON сверены с реальными выводами терминалов; структура evidence проверена `python3 .course-kit/v1/tools/check_practice.py PR03 --submission .`.