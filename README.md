# Hypercar Service Center

[![Tests](https://github.com/vladsu-dev/hypercar-service-center/actions/workflows/tests.yml/badge.svg)](https://github.com/vladsu-dev/hypercar-service-center/actions/workflows/tests.yml)

Веб-приложение на Django для автосервиса: клиент берёт талон с номером и примерным временем ожидания, а оператор вызывает следующих клиентов в порядке приоритета.

Проект выполнен в рамках курса **Python Developer** на [Hyperskill](https://hyperskill.org/) (проект *Hypercar Service Center*).

## Как это работает

Три вида обслуживания имеют разное время и приоритет в очереди:

| Услуга | URL | Время обслуживания |
|---|---|---|
| Change oil | `/get_ticket/change_oil` | 2 мин |
| Inflate tires | `/get_ticket/inflate_tires` | 5 мин |
| Get diagnostic test | `/get_ticket/diagnostic` | 30 мин |

- Клиент открывает `/menu/`, выбирает услугу и получает номер талона и примерное время ожидания.
- Оператор открывает `/processing`: видит длины очередей и кнопку **Process next**.
- «Process next» вызывает клиента с максимальным приоритетом: диагностика → шины → замена масла; внутри одной очереди — в порядке номеров.
- `/next` показывает номер вызванного клиента или сообщение «Waiting for the next client».

Очередь потокобезопасна (`threading.RLock`) и хранится в памяти процесса, поэтому после перезапуска сервера она пустая. Собственных моделей и базы данных для очереди нет: `migrate` нужен только для стандартных служебных таблиц Django.

## Запуск

Нужен Python 3.12+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Откройте [http://127.0.0.1:8000/menu/](http://127.0.0.1:8000/menu/) — меню услуг, [/processing](http://127.0.0.1:8000/processing) — пульт оператора.

Переменные окружения (необязательно): `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0` для production-режима. По умолчанию используется только development-ключ.

## Структура

```text
hypercar-service-center/
├── manage.py
├── hypercar/              # настройки и корневые URL
└── tickets/
    ├── service_queue.py   # ServiceQueue: приоритетная очередь, расчёт ожидания
    ├── views.py           # Welcome, Menu, GetTicket, Processing, Next
    ├── templates/tickets/ # menu.html, ticket.html, processing.html, next.html
    └── tests.py           # 7 тестов: очередь + HTTP-сценарии
```

## Тесты

```bash
python manage.py check
python manage.py test
```

Покрыто: выдача номеров и расчёт времени ожидания, порядок приоритетов, пустая очередь, сброс состояния, страницы приветствия/меню, получение талона, полный цикл оператора.

## Чему научился

- маршрутизация и классовые view в Django;
- шаблоны и формы с CSRF-токеном;
- проектирование потокобезопасной очереди с приоритетами;
- расчёт времени ожидания по состояниям очередей;
- тестирование и очереди, и HTTP-эндпоинтов через `django.test.Client`.

## Лицензия

[MIT](LICENSE) © 2026 Vladislav Subarev.
