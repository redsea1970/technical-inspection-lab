# Technical Inspection Lab

**Technical Inspection Lab** — учебное приложение на Python для моделирования процессов технического обследования в области информационной безопасности.

Проект демонстрирует организацию проверок, сравнение ожидаемых и наблюдаемых состояний, регистрацию отклонений, подготовку документов по результатам обследования и ведение истории.

> **Важно:** приложение использует заранее заданные симулированные данные. Оно не выполняет реальные измерения, специальные технические обследования, сертификацию или юридическую оценку соответствия требованиям.

## Возможности
- Три встроенных сценария технического обследования.
- Проверки ожидаемых и наблюдаемых значений.
- Регистрация успешных проверок и выявленных отклонений.
- Классификация отклонений по уровню важности.
- Формирование отчётов JSON и Markdown.
- Генерация документов DOCX и PDF.
- Паспорт обследования с данными организации, объекта, основания и исполнителя.
- Сохранение истории обследований в SQLite.
- Интерфейс командной строки.
- Автоматизированные тесты, статический анализ и проверка типов.

## Сценарии обследования

| Идентификатор | Назначение | Проверки |

|---|---|---:|

| `workstation` | Безопасность рабочей станции | 4 |

| `network` | Сетевой периметр | 3 |

| `secure-room` | Защищённое помещение | 3 |

## Технологический стек
- Python 3.13+
- SQLite
- python-docx — генерация DOCX
- ReportLab — генерация PDF
- pytest, pytest-cov
- Ruff
- mypy

## Архитектура

```mermaid

flowchart TD

    CLI[CLI] --> SC[Сценарии обследования]

    SC --> ENG[Механизм проверок]

    ENG --> MOD[Модели данных]

    ENG --> MD[Markdown]

    CLI --> JSON[JSON]

    CLI --> DOC[DOCX / PDF]

    CLI --> DB[SQLite]

    DB --> HIST[История обследований]

```

## Структура проекта

```text

technical-inspection-lab/

├── src/

│   └── technical_inspection_lab/

│       ├── __init__.py

│       ├── cli.py

│       ├── documents.py

│       ├── engine.py

│       ├── markdown.py

│       ├── models.py

│       ├── scenarios.py

│       └── storage.py

├── tests/

│   ├── test_cli.py

│   ├── test_documents.py

│   ├── test_engine.py

│   ├── test_markdown.py

│   └── test_storage.py

├── reports/

├── pyproject.toml

└── README.md

```

## Назначение модулей

| Модуль | Назначение |

|---|---|

| `cli.py` | Команды командной строки и запуск приложения |

| `models.py` | Модели данных, метаданные, статусы и уровни важности |

| `scenarios.py` | Встроенные сценарии и определения проверок |

| `engine.py` | Выполнение проверок и формирование результатов |

| `markdown.py` | Формирование Markdown-отчётов |

| `documents.py` | Генерация документов DOCX и PDF |

| `storage.py` | Сохранение отчётов и чтение истории из SQLite |

## Установка

Требуется Python 3.13 или новее.

```powershell

py -3.13 -m venv .venv

..venv\Scripts\Activate.ps1

python -m pip install -e ".[dev]"

```

## Использование

Посмотреть доступные сценарии:

```powershell

inspection-lab list

```

Запустить обследование и получить JSON:

```powershell

inspection-lab run workstation --format json

```

Получить Markdown:

```powershell

inspection-lab run workstation --format markdown

```

Сохранить JSON:

```powershell

inspection-lab run network --format json --output reports\network.json

```

Создать DOCX:

```powershell

inspection-lab run workstation --format docx --output reports\workstation.docx `

  --organization "Example Organization" `

  --object-name "Workstation-01" `

  --basis "Training assignment" `

  --executor "Security specialist" `

  --inspection-date "2026-12-30"

```

Создать PDF:

```powershell

inspection-lab run network --format pdf --output reports\network.pdf `

  --organization "Example Organization" `

  --object-name "Network perimeter" `

  --basis "Training assignment"

```

Для DOCX и PDF параметр `--output` обязателен.

Посмотреть историю:

```powershell

inspection-lab history

```

Справка:

```powershell

inspection-lab --help

inspection-lab run --help

```

## Форматы документов

DOCX и PDF содержат:
- название сценария;
- предупреждение об учебной симуляции;
- паспорт обследования;
- сведения об организации и объекте;
- основание и исполнителя;
- сводку результатов;
- таблицу проверок с ожидаемыми и наблюдаемыми значениями;
- описание проверок.

Для PDF используется доступный в системе шрифт с поддержкой кириллицы. В Windows предусмотрен поиск Arial или Calibri.

## Пример результата

Для сценария `workstation`:

```text

Scenario: workstation

Checks passed: 3

Findings: 1

Simulation: true

```

Сценарий содержит четыре проверки: три успешные и одно смоделированное отклонение — отключённая автоматическая блокировка экрана.

JSON-результат содержит признак симуляции:

```json

{

  "simulation": true,

  "passed_count": 3,

  "findings_count": 1

}

```

## Проверки качества

Запуск тестов:

```powershell

pytest -q

```

Проверка покрытия:

```powershell

pytest --cov=technical_inspection_lab --cov-report=term-missing

```

Статический анализ:

```powershell

ruff check .

mypy src tests

```

Текущий результат проверок:
- 18 автоматизированных тестов пройдены;
- Ruff — без ошибок;
- mypy — без ошибок.

## Ограничения
- Используются только заранее определённые демонстрационные сценарии.
- Результаты не являются результатами реального технического обследования.
- Приложение не взаимодействует с измерительным оборудованием и не собирает реальные данные об объектах.
- Выявленные отклонения предназначены для демонстрации логики обработки результатов.
- Документы являются учебными шаблонами, а не официальными актами или заключениями.
- Проект не заменяет работу специалистов, нормативную оценку, сертификацию или официальные процедуры контроля.

## Назначение проекта

Проект создан в образовательных и портфолио-целях. Он демонстрирует применение Python, SQLite, типизированных моделей данных, CLI, автоматизированного тестирования и генерации структурированных документов в предметной области информационной безопасности.
