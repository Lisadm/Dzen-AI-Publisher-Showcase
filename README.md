<div align="center">

# Dzen AI Publisher Showcase

### Evidence coverage → AI agents → hybrid RAG → human approval → publishing

A sanitized, runnable reference implementation inspired by a production editorial system.

[Portfolio](https://dim-2id.vercel.app) · [Telegram](https://t.me/dim_2id)

</div>

## О проекте

Production-версия Dzen AI Publisher круглосуточно собирает контентные сигналы, формирует темы, проводит статью через специализированных AI-агентов, подбирает релевантный товар через hybrid RAG и отправляет результат человеку на согласование перед публикацией.

Этот репозиторий — изолированный showcase без истории приватного проекта. Он демонстрирует ключевые инженерные решения, но не содержит данные клиентов, реальные товары, production-промпты, токены, browser sessions или инфраструктурную конфигурацию.

## Браузерное демо

[Открыть демо на GitHub Pages](https://lisadm.github.io/Dzen-AI-Publisher-Showcase/).

Отметьте два синтетических источника как проверенные, подготовьте черновик и согласуйте его. Попробуйте имитацию публикации с незагруженной обложкой или изменённым текстом. Затем выберите совпадающую ревизию и повторите попытку. Демо выполняет сверку локально и использует подготовленный текст учебной статьи.

Для локального просмотра запустите `python -m http.server 8000 --bind 127.0.0.1 --directory docs` из корня репозитория и откройте [локальную страницу](http://127.0.0.1:8000/). Проверка логики демо запускается командой `node --test tests/browser.test.mjs`.

## Что демонстрирует код

- проверку обязательных аспектов по проверенным источникам с дедупликацией до генерации;

- последовательный agent pipeline: writer → safety → product integration → editor;
- гибридный retrieval: TF-IDF + semantic expansion + category routing;
- обязательную human-in-the-loop границу перед публикацией;
- сверку заголовка, текста и обложки с одобренной версией;
- correlated tracing каждого шага;
- офлайн eval-набор для качества поиска;
- dependency-free demo, который не обращается к сети и не требует API-ключей.

## Архитектура

```text
Topic brief → Evidence coverage ──missing──► Awaiting evidence
                      │
                 all covered
                      ▼
 Writer Agent ──► Safety Agent ──► Hybrid RAG ──► Editor Agent
                                       │               │
                              synthetic catalog        ▼
                                                  Human approval
                                                    │       │
                                             reject │       │ approve
                                                    ▼       ▼
                                                  Draft   Verify preview
                                                            │
                                                            ▼
                                                         Publisher
```

Production adapters can connect LLM providers, Telegram approval, a real catalog, image generation and browser publishing without changing the orchestration contract.

## Быстрый запуск

Требуется Python 3.11 или новее.

```bash
python -m venv .venv
python -m pip install -e .
python -m dzen_showcase.demo
```

Для проверки без установки зависимостей из сети в Linux/macOS можно запустить `PYTHONPATH=src python -m dzen_showcase.demo`.

Демо использует только вымышленные товары и заранее размеченную метаинформацию об источниках. Первый сценарий проверяет все обязательные аспекты, дедуплицирует источники по идентификатору, затем проходит через имитацию ручного согласования и выводит статью в консоль. Во втором сценарии непроверенный источник не закрывает обязательный аспект: появляется `hold_status=awaiting_evidence`, а генерация и публикация не запускаются. Свойство `vetted` — входная редакционная отметка, а не автоматическая проверка источника; демо не собирает и не скачивает публикации.

Третий сценарий имитирует редактор, в котором обложка ещё не загрузилась. Сверка останавливает отправку с результатом `cover_status=publication_blocked`. При совпадении заголовка, текста и обложки адаптер публикует только проверенную ревизию.

## Тесты и evals

```bash
python -m unittest discover -s tests -v
python -m dzen_showcase.evals
```

Тесты проверяют поиск, покрытие источниками, ручное согласование, сверку обложки, локальную публикацию, медицинский дисклеймер и трассировку.

## Границы публичной версии

Намеренно исключены:

- API-токены, cookies и Playwright session state;
- реальные статьи, комментарии, товары и аналитика;
- production-базы, индексы, traces, логи и screenshots;
- IP-адреса, systemd/nginx-конфигурация и deploy credentials;
- коммерческие prompts, scraping rules и обходные интеграции.

`.env.example` содержит только пустые placeholders. Настоящий `.env` игнорируется Git.

## Production case study

Полная приватная система дополнительно включает планировщик, несколько LLM-провайдеров, генерацию обложек, Telegram Mini App, браузерную публикацию, контроль стоимости, health checks и rollback-aware deployment.

Подробности: [портфолио AI-разработчика](https://dim-2id.vercel.app/#work).

## Контакты

- Telegram: [@dim_2id](https://t.me/dim_2id)
- Email: [agnilisadm@gmail.com](mailto:agnilisadm@gmail.com)

## License

[MIT](LICENSE)

