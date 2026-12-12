# От первой заявки до Support Copilot

[Начать первое занятие](../projects/support_copilot/first_model/README.md) · [Найти задание по ID](route-index.md) · [Отметить результат](../progress.md)

Если хочешь разрабатывать продукт целиком, выбери **`applied-ai`**. Для специализации на моделях и эксплуатации есть `ml-engineer`, для текстов и поиска — `applied-nlp`. Начало общее. Менять маршрут можно в любой момент, зачтённые пункты сохраняются.

## Первое занятие

Сначала пройди [настройку Windows и PyCharm](setup.md). Запусти команды из корня репозитория.

```powershell
uv sync --locked
uv run python scripts/learn.py validate-env
uv run python scripts/learn.py next applied-ai
```

За 60–90 минут пройди `python-environment` → `python-control-flow` → `support-first-model` по [одной инструкции](../projects/support_copilot/first_model/README.md). На выходе у тебя работающий классификатор, собственная функция подсчёта ошибок и пять новых запросов с ожидаемыми ответами. Сохрани особенно неудачные примеры. В конце курса объяснишь, кому и почему их нужно передать.

На следующих занятиях открывай файл, который показывает `next`. Перед запуском примера спрогнозируй результат. Упражнение реши в указанном файле и выполни `check` для его ID. Затем попробуй другой вход. Сам поставь отметку `[x]` в [чеклисте](../progress.md). Команды `next` и `status` только читают отметки.

## Общая база

Номера взяты из [навигатора](route-index.md). Один пункт может потребовать нескольких занятий. Математика встроена в практику. Открой её тогда, когда понадобится соответствующее понятие.

| Шаги | Материал | Что уметь к концу этапа |
|---|---|---|
| 4–10 | [Python](../modules/01_python_core/README.md) и [сравнение с Java](java-to-python-cheatsheet.md) | Объяснить изменение объекта через вторую ссылку, найти дубликаты за один проход, проверить функцию тестом |
| 11–19 | [NumPy и Pandas](../modules/03_data_foundations/README.md), [векторы, проекции и SVD](../modules/00_math/01_vectors/README.md) | Предсказать форму массива, посчитать скалярное произведение и показать, что пропало после сжатия матрицы |
| 20–37 | [Вероятность и энтропия](../modules/00_math/02_probability/README.md), статистика, разбиения и метрики | Показать, как две модели с одинаковой точностью дают разную потерю. Исключить признаки из будущего. Оценить неопределённость сравнения |
| 38–47 | [Классический ML](../modules/04_machine_learning/README.md) | Определить момент прогноза, собрать простую модель для сравнения, обучать преобразования внутри каждого разбиения, объяснить ошибки по группам |
| 48–53 | [Производные](../modules/00_math/03_gradients/README.md) → [векторный шаг](../modules/04_machine_learning/07_training_bridge/README.md) → выбор модели | Вручную обновить веса и смещение. Проверить направление и величину шага численно. Выбрать порог на валидации |
| 54–60 | [kNN](../modules/04_machine_learning/exercises/knn_mechanics/README.md), [MSE, BCE и L2](../modules/04_machine_learning/exercises/gradient_derivations/README.md), [двухслойная сеть на NumPy](../labs/07_neural_networks/numpy_mlp/README.md) | Вывести градиенты по параметрам, проверить их конечными разностями и найти неверный знак или ось |
| 61–64 | [Ridge и PCA](../modules/04_machine_learning/exercises/linear_geometry/README.md), [бустинг](../modules/04_machine_learning/exercises/tree_boosting/README.md), [устойчивость обучения](../modules/03_data_foundations/exercises/training_stability/README.md) и [проект на данных UCI](../projects/external_tabular/README.md) | Защитить разбиение, повторить обучение с разными начальными значениями, показать, как меняется вывод при малом объёме данных |
## Собственная нейросеть и внешний эксперимент

1. **Шаги 65–73.** Разбери модели данных Python и генераторы. Зафиксируй [эксперимент](../projects/document_intelligence_lab/experiment_management/README.md), затем напиши [цикл PyTorch](../labs/01_pytorch_foundations/README.md). Сравни [оптимизаторы и регуляризацию](../labs/07_neural_networks/optimization/README.md), обучи [свёрточную сеть](../labs/07_neural_networks/cnn/README.md). Проверь возобновление обучения и найди причину сбоя.
2. **Шаги 74–79.** Разбери [токенизатор и энкодер](../labs/02_huggingface_models/README.md). Вычисли [охват данных за несколько шагов](../labs/02_huggingface_models/epoch_budget/README.md). После внимания обучи [маленький Transformer](../labs/08_small_transformer/01_causal_lm/README.md), измерь [эффект INT8](../labs/08_small_transformer/02_quantization/README.md) и вернись к [Trainer](../labs/02_huggingface_models/trainer_workflow/README.md).
3. **Шаги 80–81.** Воспроизведи [исходный классификатор](../projects/document_intelligence_lab/part_a1/README.md). На [внешних обращениях](../projects/document_intelligence_lab/external_model_study/README.md) сравни TF-IDF, замороженный и дообученный MiniLM на одном разбиении. Подбери бюджет на валидации. Сохрани исходные данные, версии, веса, токенизатор, прогнозы и журнал ошибок. Они понадобятся при запуске API.

## Python и сервисы для эксплуатации

| Шаги | Материал | Что уметь к концу этапа |
|---|---|---|
| 82–133 | [Python async](../modules/01_python_core/10_asyncio/theory.md), [отмена задач](../modules/01_python_core/exercises/async_lifecycle/README.md), [упаковка](../modules/01_python_core/exercises/package_delivery/README.md), [бэкенд](../modules/02_python_backend/README.md), [миграции](../modules/02_python_backend/exercises/schema_migrations/README.md) и [Banking AI Lab](../projects/banking_ai_lab/README.md) | Проверить отмену запроса, установить пакет в чистой среде, сохранить данные при миграции, протестировать API и хранилище |

Блок 82–133 можно изучать параллельно с данными и моделями. Если выбрал такой ритм, открывай боковые задания из навигатора. Отмечай их в общем чеклисте. `next` будет продолжать с первого незавершённого пункта по порядку трека.

## Развилка после общей базы

Для `ml-engineer` переходи к эксплуатации. Для `applied-ai` и `applied-nlp` пройди следующие этапы по своему треку.

| Навык | Что предъявить |
|---|---|
| [Извлечение сущностей](../labs/02_huggingface_models/token_classification/README.md), [LLM](../modules/05_llm_engineering/README.md), [SFT и LoRA](../labs/04_llm_finetuning/README.md) | Разметка частей слов, маска потерь и сравнение исходной модели, промпта и адаптера на одних примерах |
| [Поиск](../modules/06_rag/README.md) и [реальные эмбеддинги](../labs/03_real_rag/README.md) | Сравнение лексического и векторного поиска, измерение вклада повторного ранжирования |
| [Сквозной RAG](../labs/03_real_rag/end_to_end/README.md) и [оценка отказов](../labs/03_real_rag/end_to_end/balanced/README.md) | Порог, выбранный на dev, отдельная проверка полезных ответов и отказов на закрытых вопросах. Прочти требования обоих заданий до подготовки набора |
| [Агенты](../modules/07_agents/README.md), только `applied-ai` | Ограниченный цикл, разрешения на действия, восстановление после прерывания и разбор трассы |

## Эксплуатация и выпуск

Все три трека требуют [эксплуатационных навыков](../modules/08_production_ai/README.md). Проверь [повторную доставку данных](../projects/document_intelligence_lab/data_pipeline/README.md) и [перезапуск сервиса](../projects/document_intelligence_lab/production_readiness/README.md). Затем в [`support-model-serving`](../projects/support_copilot/serving/README.md) подключи **свой** дообученный MiniLM, сравни прямые прогнозы с HTTP, измерь задержку и восстанови предыдущую версию. Здесь заканчивается технический маршрут `ml-engineer`.

В `applied-ai` дополнительно проведи [оценку релиза](../projects/document_intelligence_lab/release_eval/README.md). Для обоих прикладных треков защити [Support Copilot](../projects/support_copilot/README.md). Покажи, как запрос проходит от модели до черновика со ссылкой или передачи оператору. Обоснуй решение о выпуске на собственных проверочных вопросах.

Последний технический пункт обоих прикладных маршрутов — [отдельные измерения vLLM](../labs/05_model_serving/assessment/README.md) в Linux или WSL. До готовности среды можешь пройти защиту продукта. Для полного `check-track` этого трека измерения всё равно потребуются. [Развёртывание в AWS](../projects/document_intelligence_lab/cloud_rollback/README.md) выполняется по желанию и требует отдельного бюджета.

## Команды и материалы

```powershell
uv run python scripts/learn.py inventory
uv run python scripts/learn.py track ml-engineer
uv run python scripts/learn.py track applied-ai
uv run python scripts/learn.py track applied-nlp
uv run python scripts/learn.py check math-gradients
```

Итоговый `check-track` запускай в среде с группами выбранной специализации. Смотри [практику инструментов](applied-tools-practice.md), [настройку окружений](compute-guide.md) и [критерии защиты](readiness-assessment.md). Техническая проверка не редактирует чеклист. Исторические планы и результаты авторских запусков собраны в [справочнике](roadmap.md).
