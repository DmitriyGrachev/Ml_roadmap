# Как связаны темы и проекты

[Первое занятие](../projects/support_copilot/first_model/README.md) · [Учебная карта](learning-map.md) · [Навигатор](route-index.md) · [Прогресс](../progress.md)

С нуля в ML начни с **`applied-ai`**. Отведи первое занятие на настройку Python, короткий цикл и первую модель поддержки. Сперва зафиксируй, какой ответ ты ожидаешь. Запусти пример, объясни хотя бы одну ошибку и проверь свою реализацию на другом входе. После занятия отметь завершённые ID в чеклисте.

```powershell
uv run python scripts/learn.py next applied-ai
```

Команда читает [маршруты](../learning_tracks.toml) и твои отметки. [Каталог](../curriculum.toml) связывает ID с заданиями и тестами. Порядок файлов на диске и порядок добавления материалов могут отличаться от последовательности обучения.

## Один запрос на разных этапах

Клиент пишет «I need to switch to my other account». Сохрани этот пример и придумай ещё два. Для одного из них должно требоваться уточнение.

| Этап | Что проверить в продукте |
|---|---|
| [Первая модель](../projects/support_copilot/first_model/README.md) | К какой категории отнесена строка? Что произойдёт при замене знакомого слова синонимом? |
| [Данные](../modules/03_data_foundations/README.md) и [ML](../modules/04_machine_learning/README.md) | Не попала ли почти такая же формулировка в обучение? Насколько полезно правило, которое всегда выбирает один класс? |
| [Градиентный шаг](../modules/04_machine_learning/07_training_bridge/README.md) и [PyTorch](../labs/01_pytorch_foundations/README.md) | Как меняется потеря после одного обновления? Можно ли повторить вычисление из сохранённых параметров? |
| [Hugging Face](../labs/02_huggingface_models/README.md) | Как разбиение на токены и маска влияют на представление запроса? На каких примерах простая линейная модель лучше? |
| [LLM](../modules/05_llm_engineering/README.md) и [поиск](../modules/06_rag/README.md) | Есть ли разрешённый актуальный источник? Подтверждает ли он текст черновика? |
| [Агенты](../modules/07_agents/README.md) | Где требуется подтверждение оператора? Убедись, что повтор запроса не приводит к повторному действию |
| [Эксплуатация](../modules/08_production_ai/README.md) и [свой API](../projects/support_copilot/serving/README.md) | Совпадает ли ответ модели через HTTP с локальным? Как доказать восстановление старой версии? |
| [Support Copilot](../projects/support_copilot/README.md) | Покажи обоснованный черновик, корректную передачу оператору и один неудачный случай. Какую часть системы следует изменить? |

Это открытые примеры для отладки. Финальное качество измеряй на других обращениях, отложенных до выбора параметров.

## Зачем нужны остальные проекты

- [Banking AI Lab](../projects/banking_ai_lab/README.md) связывает CSV, отчёты, Pandas, FastAPI и PostgreSQL. Его удобно проходить вместе с остальным Python и backend, параллельно с моделями. Помогут [моделирование данных](../modules/01_python_core/05_data_modeling/theory.md), [исключения и ввод-вывод](../modules/01_python_core/06_exceptions_io/theory.md), [тесты](../modules/01_python_core/09_testing/theory.md) и [задачи вне банковского домена](neutral-practice.md).
- [Табличный проект UCI](../projects/external_tabular/README.md) проверяет, как ты выбираешь разбиение, защищаешь признаки от утечки и сравниваешь модели с учётом неопределённости.
- [Document Intelligence Lab](../projects/document_intelligence_lab/README.md) даёт внешнее сравнение классификаторов, сохранённый MiniLM и практику эксплуатации. Сохрани папку эксперимента для запуска в Support Copilot.
- В [итоговой защите](readiness-assessment.md) покажи воспроизводимый эксперимент и изменение постановки. Для открытых задач используй [вопросы к исследованию](project-defense.md). Честное ухудшение относительно простой модели — полезный результат, если понятно, как ты его измерил.

## Когда менять окружение

Для первого дня достаточно [базовой установки](setup.md). NumPy идёт одиннадцатым шагом. Перед PyTorch выбери [группу зависимостей](applied-tools-practice.md) и проверь [ресурсы машины](compute-guide.md#rtx5060-profile). Для [сервинга](../labs/05_model_serving/README.md) и [жизненного цикла](../labs/06_ml_lifecycle/README.md) есть отдельные инструкции. Прикладные треки завершаются измерениями vLLM на [Linux или WSL](compute-guide.md#vllm-linux-route) после защиты продукта.

## История материалов и проверок

The first implemented learning wave covers Modules 01–03, extended by Modules 04–08. Следующие записи отражают состояние проекта на дату соответствующей проверки. Для текущей последовательности используй [учебную карту](learning-map.md).

- [План расширения](ai-ml-extension-plan.md) · [Обзор покрытия](roadmap-coverage-review.md) · [Матрица навыков](skills-matrix.md) · [Выборка вакансий от 29 октября 2026 года](job-market-comparison-2026-10-29.md).
- [Первая волна](wave1-verification.md) · [Задачи второй волны](wave2-coverage.md) · [Проверки второй волны](wave2-verification.md) · [Пять дополнений](five-gaps-verification.md).
- [Python](r01-verification.md) · [Backend и SQL](r02-verification.md) · [План лабораторных работ](superpowers/plans/2026-10-11-remaining-roadmap.md) · [Журнал лабораторных](remaining-roadmap-verification.md).
- [MLflow, Qdrant и PEFT](local-runtime-continuation.md) · [Поиск MiniLM](../labs/03_real_rag/verification.md#minilm-local) · [Локальный генератор](local-generator-verification.md) · [Проверки ML Engineer](ml-engineer-readiness-verification.md) · [Прикладные инструменты](applied-tools-verification.md).
