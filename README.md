# AI Engineer Roadmap

[Начать первое занятие](projects/support_copilot/first_model/README.md) · [Все задания по порядку](docs/route-index.md) · [Мой прогресс](progress.md)

**Что ответить клиенту, который хочет сменить аккаунт?** А если он просит удалить профиль или вернуть деньги? В первый день ты обучишь простой классификатор заявок и найдёшь его ошибки. К выпуску соберёшь [Support Copilot](projects/support_copilot/README.md) — помощника оператора. Он определяет тему, ищет актуальную инструкцию и готовит черновик с источником либо передаёт вопрос человеку.

Курс рассчитан на разработчика с опытом Java/Spring и нулевой подготовкой в ML. Рекомендуемый маршрут — **`applied-ai`**. Первое занятие занимает примерно 60–90 минут. Достаточно CPU. Ключи API, платные сервисы, GPU и заранее скачанные модели для старта не нужны.

## День 1. Первый прогноз

Открой PowerShell в корне репозитория. При первой установке `uv` скачает зависимости. В PyCharm выбери интерпретатор `.venv\Scripts\python.exe` и корень проекта как рабочую папку. Если `uv` ещё нет, начни с [настройки Windows](docs/setup.md).

```powershell
uv sync --locked
uv run python scripts/learn.py validate-env
uv run python scripts/learn.py next applied-ai
```

[Открой инструкцию на всё занятие](projects/support_copilot/first_model/README.md). В ней три пункта из чеклиста.

| Шаг | Что сделать | Когда двигаться дальше |
|---|---|---|
| 1. [Окружение](modules/01_python_core/00_environment/README.md) | `python-environment`. Запусти пример и найди используемый интерпретатор | Можешь повторить запуск в терминале |
| 2. [Цикл и условие](modules/01_python_core/00_environment/practice/README.md) | `python-control-flow`. Реализуй подсчёт строк нужной длины | Проходит строгая проверка и понятны пограничные случаи |
| 3. [Модель поддержки](projects/support_copilot/first_model/README.md) | `support-first-model`. Сравни простое правило с TF-IDF и логистической регрессией. Напиши `mistake_count` | Проверка прошла, ты разобрал ошибку и попробовал пять своих запросов |

Для быстрого просмотра модели после установки выполни одну команду.

```powershell
uv run python -m projects.support_copilot.first_model.demo --text "I need a refund"
```

У модели четыре категории про аккаунты. Может ли она честно сказать «такой темы нет»? Запиши, что получилось. Позже это наблюдение пригодится, когда будешь решать, в каких случаях звать оператора.

## Как продолжить завтра

Отметь свои результаты в [progress.md](progress.md). `[ ]` означает «предстоит», `[~]` — «в работе», `[x]` — «готово». Статус общий для всех маршрутов. Команда `next` читает твои отметки и показывает ближайший незавершённый ID и путь к материалу. Она ничего не записывает. После первых трёх отметок следующий шаг — [объектная модель Python](modules/01_python_core/01_object_model/README.md).

```powershell
uv run python scripts/learn.py next applied-ai
uv run python scripts/learn.py status
```

Если `next` снова показывает уже прочитанное, проверь отметку в чеклисте. Нужный файл также легко открыть по ID в [навигаторе](docs/route-index.md). Нумерация папок показывает темы, порядок обучения задаёт маршрут.

| Маршрут | Результат |
|---|---|
| `applied-ai` · основной | Классификация, поиск и генерация, управляемые вызовы инструментов, оценка релиза и защита Support Copilot |
| `applied-nlp` | Тексты, извлечение сущностей, поиск и адаптация моделей. Тот же выпускной продукт с акцентом на качество ответов |
| `ml-engineer` | Эксперименты на внешних данных, PyTorch, дообучение MiniLM и запуск своей модели через HTTP с проверкой отката |

В [учебной карте](docs/learning-map.md) есть контрольные результаты каждого этапа. NumPy начинается на шаге 11, PyTorch — на 68-м, Hugging Face — на 74-м. Остальной Python и backend можно проходить параллельно с данными и ML. Для двух прикладных треков отдельный зачёт vLLM стоит **после** выпускного проекта. Linux или WSL понадобятся к этому этапу.

## Как проверить решение

Пиши код в указанном файле задания. В шаблонах оставлены `NotImplementedError`. Команда `test` допускает незаполненные части как `xfail`. Команда `check` требует завершения обязательных проверок. Используй ID конкретного упражнения, поскольку проверка целого урока может охватывать сразу несколько задач.

```powershell
uv run python scripts/learn.py check python-control-flow
uv run python scripts/learn.py test support-first-model
uv run python scripts/learn.py check support-first-model
uv run python -m projects.support_copilot.first_model.demo --student
```

Если задание ещё не решено, строгая проверка ожидаемо завершится с ошибкой. Для исследования дополнительно нужны собственный эксперимент и [защита решений](docs/readiness-assessment.md). Правила и примеры собраны в [руководстве по проверкам](docs/testing-exercises.md).

## Справочник команд

Полный каталог содержит 206 материалов. `track` показывает пункты выбранной специализации, `list` перечисляет весь каталог в порядке регистрации.

```powershell
uv run python scripts/learn.py inventory
uv run python scripts/learn.py list
uv run python scripts/learn.py track applied-ai
uv run python scripts/learn.py track applied-nlp
uv run python scripts/learn.py track ml-engineer
```

После первого дня пригодятся [коллекции](modules/01_python_core/02_collections/README.md), [поиск дубликатов](modules/01_python_core/02_collections/exercises/detect_duplicates/README.md) и [индекс слов](modules/01_python_core/exercises/word_index/README.md).

```powershell
uv run python scripts/learn.py test python-collections
uv run python scripts/learn.py check python-detect-duplicates
uv run python scripts/learn.py check python-word-index
```

Полная проверка репозитория нужна при изменении материалов. Для ежедневной учёбы достаточно команд конкретного задания.

```powershell
uv run pytest
uv run pytest modules/01_python_core
uv run ruff check .
uv run ruff format --check .
uv run --group migrations python -m mypy
```

## Справочные материалы

- [Как учиться](docs/learning-rules.md) · [Java → Python](docs/java-to-python-cheatsheet.md) · [Практика вне банковской темы](docs/neutral-practice.md)
- [Связи между темами и проектами](docs/roadmap.md) · [Работа с библиотеками](docs/applied-tools-practice.md) · [CPU, GPU и группы зависимостей](docs/compute-guide.md)
- [Первая модель](projects/support_copilot/first_model/README.md) → [внешнее сравнение моделей](projects/document_intelligence_lab/external_model_study/README.md) → [свой MiniLM в API](projects/support_copilot/serving/README.md) → [защита Support Copilot](projects/support_copilot/README.md)
- [Проверка релиза](projects/document_intelligence_lab/release_eval/README.md) · [Облачная практика по выбору](projects/document_intelligence_lab/cloud_rollback/README.md)

Для внешних исследований проверь лицензию, сохрани версии и контрольные суммы данных и весов. Не добавляй в Git клиентские обращения, пароли и ключи.

## Repository structure

Modules 01–08 are implemented. The mathematics exercises are integrated into the data and ML lessons.

```text
ai-engineer-roadmap/
├── modules/00_math/
├── modules/01_python_core/
├── modules/02_python_backend/
├── modules/03_data_foundations/
├── modules/04_machine_learning/
├── modules/05_llm_engineering/
├── modules/06_rag/
├── modules/07_agents/
├── modules/08_production_ai/
├── labs/
├── projects/support_copilot/
├── projects/banking_ai_lab/
├── projects/document_intelligence_lab/
├── datasets/
├── scripts/
├── src/roadmap_tools/
└── tests/integration/
```

[Лицензия MIT](LICENSE)
