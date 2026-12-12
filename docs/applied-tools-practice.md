# Практикумы по инструментам AI-инженера

[Первое занятие](../projects/support_copilot/first_model/README.md) · [Карта обучения](learning-map.md) · [Навигатор по ID](route-index.md)

В этой памятке найди нужную библиотеку, выбери окружение и проверь, что сможешь сделать самостоятельно. Общий порядок обучения задаёт `uv run python scripts/learn.py next applied-ai`. Начни с классификатора обращений на CPU. Дополнительные библиотеки устанавливай по мере необходимости.

## Где применять каждый инструмент

| Инструмент / задача | Где учиться | Что нужно сделать самому |
|---|---|---|
| NumPy | [Векторизация с масками](../modules/03_data_foundations/exercises/vectorized_features/README.md) | Стандартизация по наблюдаемым значениям, axes/broadcasting, нулевые векторы, cosine top-k с устойчивыми ties; объяснить память временных массивов |
| Pandas | [Point-in-time признаки](../modules/03_data_foundations/exercises/point_in_time_features/README.md) | Признаки в момент каждого запроса, исключение будущих и одновременных событий, сохранение identity/order, пустая история |
| scikit-learn | [Выбор pipeline и inspection](../modules/04_machine_learning/exercises/sklearn_selection/README.md) | ColumnTransformer, missing/category handling, group-disjoint CV, train-only fit, подбор C и heldout permutation importance |
| PyTorch | [Эффективность обучения](../labs/01_pytorch_foundations/exercises/training_efficiency/README.md) | Эквивалентность gradient accumulation полному batch, в том числе неравные micro-batches; отдельно реальные CUDA/AMP memory/time измерения |
| HF Datasets / Trainer / Accelerate | [Trainer workflow](../labs/02_huggingface_models/trainer_workflow/README.md) | Batched Dataset.map, dynamic collator, TrainingArguments/metrics, best validation checkpoint, сохранение и resume |
| Transformers / NER | [Token classification](../labs/02_huggingface_models/token_classification/README.md) | Subword alignment и -100, BIO entities, реальные token-classifier loss/predictions, exact span metrics, truncation и новый домен |
| TRL / PEFT | [SFT и LoRA](../labs/04_llm_finetuning/sft_workflow/README.md) | Chat template, assistant/completion loss mask, SFTTrainer, LoRA и adapter reload; base/prompt/adapter comparison на одном holdout |
| Sentence Transformers / CrossEncoder | [Нейросетевой reranker](../labs/03_real_rag/neural_reranking/README.md) | Настоящее парное scoring, candidate recall, MRR/nDCG, latency, сравнение с retrieval до reranking |
| Sentence Transformers | [Адаптация embeddings](../labs/03_real_rag/embedding_adaptation/README.md) | Query/positive/hard-negative данные, contrastive objective, query/family splits, baseline/adapted retrieval и reload |
| MLflow / Optuna | [Управление экспериментами](../projects/document_intelligence_lab/experiment_management/README.md) | Ограниченный validation-only search, trials/runs/params/artifacts, выбор модели, локальный reload и повторение predictions |
| vLLM | [Измерения и артефакты](../labs/05_model_serving/assessment/README.md) | Собственный summary сырых измерений, настоящий Linux/vLLM запуск, перезапуск, integrity/identity checks и защита |

## Как связать практикумы с продуктом

1. **Первая версия.** Измерь ошибки [TF-IDF и логистической регрессии](../projects/support_copilot/first_model/README.md). На шаге 11 переходи к NumPy. Проверь форму массива, доступность каждого признака в момент обращения и независимость обучающей и проверочной частей. Полученные навыки примени на [публичных табличных данных](../projects/external_tabular/README.md).
2. **Обучение с нуля.** Построй [MLP на NumPy](../labs/07_neural_networks/numpy_mlp/README.md). Освой [ручной цикл PyTorch](../labs/01_pytorch_foundations/README.md), [оптимизаторы](../labs/07_neural_networks/optimization/README.md) и [CNN](../labs/07_neural_networks/cnn/README.md). На задаче с изображениями проверь, переносится ли навык диагностики за пределы классификации текстов.
3. **Адаптация.** После токенизации и [расчёта бюджета дообучения](../labs/02_huggingface_models/epoch_budget/README.md) разберись с механизмом внимания. Обучи [маленькую языковую модель](../labs/08_small_transformer/01_causal_lm/README.md), измерь [эффект INT8](../labs/08_small_transformer/02_quantization/README.md). Перенеси свой цикл обучения в Trainer. Для [внешнего проекта](../projects/document_intelligence_lab/external_model_study/README.md) сохрани веса дообученного MiniLM вместе с токенизатором.
4. **Помощь оператору.** В прикладных треках сравнивай кандидатов на одних и тех же обращениях. Определи отдельно, найдена ли статья, полезен ли черновик и вовремя ли модель [передаёт сложный вопрос человеку](../labs/03_real_rag/end_to_end/balanced/README.md). Прикладной NLP включает извлечение сущностей, поиск и адаптацию. Основной маршрут `applied-ai` также охватывает управление агентами и проверку релиза.
5. **Эксплуатация.** На всех треках подключи [свой MiniLM к HTTP-сервису](../projects/support_copilot/serving/README.md), сравни прогнозы до и после запуска, измерь задержку и проверь откат. Для `applied-ai` и `applied-nlp` защити [Support Copilot](../projects/support_copilot/README.md). Затем выполни отдельные [измерения vLLM](../labs/05_model_serving/assessment/README.md) для полного зачёта трека.

## Как выбрать окружение

`uv sync --locked` готовит базовую среду. Для обучения на CPU достаточно добавлять группы по мере прохождения.

| Группа | Для чего | Включает |
|---|---|---|
| `training` | PyTorch, Hugging Face и учебная квантизация INT8 | Torch, Transformers, Datasets |
| `trainer` | Trainer и NER | training + Accelerate |
| `sft` | SFT/LoRA | finetuning + TRL (Accelerate/PEFT входят в зависимость) |
| `ranking` | CrossEncoder и embedding adaptation | trainer + Sentence Transformers |
| `experiments` | MLflow/Optuna | tracking + Optuna |
| `quantization` | Только отдельный GPU/QLoRA путь | bitsandbytes для отдельной совместимой среды |

Для практики с PyTorch в PowerShell можешь создать отдельную среду. При переходе к более поздним практикумам расширь набор групп.

```powershell
$env:UV_PROJECT_ENVIRONMENT = ".venv-training"
uv sync --locked --group training
uv run --no-sync python -m labs.01_pytorch_foundations.example
```

Позже, для комплексной проверки нескольких практикумов в той же среде, выполни следующие команды.

```powershell
uv sync --locked --group migrations --group trainer --group sft --group ranking --group experiments
uv run --no-sync python scripts/learn.py test lab-hf-trainer-workflow
```

В PyCharm выбери `.venv-training\Scripts\python.exe` и корень репозитория как рабочую папку. В Linux путь к интерпретатору — `.venv-training/bin/python`. После установки запускай этот Python напрямую либо используй `uv run --no-sync`. Обычная синхронизация без указания нужных групп может удалить дополнительные пакеты. Для перехода к базовой среде в PowerShell выполни `Remove-Item Env:UV_PROJECT_ENVIRONMENT`, если переменная установлена.

Установка библиотек не загружает веса и датасеты. В практикумах с предобученными моделями отдельно подготовь файлы с зафиксированной версией. Прочти условия использования данных и сохрани контрольные суммы. Комплект зависимостей для каждой задачи указан в её README.

## Как выбрать метод адаптации

| Подход | Что меняется | Как проверить результат |
|---|---|---|
| Замороженный энкодер | Обучается только классификатор поверх готовых признаков | Сверить исходные веса и сравнить с TF-IDF |
| Дообучение энкодера | Меняются разрешённые блоки и классификатор | Сравнить с замороженной версией и воспроизвести прогноз после перезагрузки |
| SFT | Для обучения заданы желаемые ответы | Проверить, какие токены входят в потерю, измерить качество на отложенных запросах |
| LoRA | База заморожена, обучаются небольшие матрицы адаптера | Сравнить исходную модель, улучшенный промпт и адаптер |
| QLoRA | Адаптеры работают с квантованной базой | В отдельной совместимой среде измерить память, время и качество |
| Адаптация эмбеддингов | Меняются расстояния между представлениями вопроса и документа | Проверить ошибочные отрицательные пары и полноту поиска на новых формулировках |
| CrossEncoder | Кандидаты сортируются по совместной оценке вопроса и документа | При одинаковом наборе кандидатов измерить качество ранжирования и задержку |

SFT задаёт учебный сигнал, LoRA определяет, какие параметры обучаются. Их можно использовать вместе. Позже при наличии пар предпочтений можно исследовать DPO, при ограничении стоимости запросов — дистилляцию, при специфической терминологии — продолжение предобучения на профильных текстах. Каждый эксперимент начинай с гипотезы и простого варианта для сравнения.

## Что показывать на защите

- До запуска назови формы тензоров и объясни, какие параметры получат градиент. Проверь своё объяснение на одной строке.
- Воспроизведи результат в чистом процессе. Зафиксируй исходные данные, разбиения, версии, параметры, число просмотренных примеров, прогнозы, задержку и ограничения.
- До открытия финальной выборки выбери порог, промпт и число эпох на валидации. Разбери ошибки лучшей модели. Объясни, при каких условиях простая версия выгоднее.
- Перенеси решение на новую формулировку или предметную область. Покажи, что изменилось в разметке и как это повлияло на оценку. Подробные вопросы собраны в [рубрике защиты](readiness-assessment.md).

## Ноутбук с 8 ГБ видеопамяти

В базовой конфигурации для обучения закреплена CPU-версия PyTorch. Наличие видеокарты само по себе её не меняет. Для CUDA, QLoRA и vLLM подготовь отдельное совместимое окружение по [руководству по вычислениям](compute-guide.md). Зафиксируй драйвер и версии библиотек. Для оценки памяти измерь пиковое потребление при выбранных длине контекста, размере батча и точности. Помимо весов место занимают активации, состояние оптимизатора и кэш генерации.

Сначала запусти небольшой энкодер или маленькую языковую модель. Тест на случайных весах проверяет вычисления, а для выводов о качестве нужны реальные прогнозы. В [журнале PA1](applied-tools-verification.md) зафиксированы предыдущие проверки материалов. Сведения о ролях в [выборке вакансий](job-market-comparison-2026-10-29.md) относятся к дате её составления.
