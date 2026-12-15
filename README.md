# HW-calculator

[![Проверки и сборка](https://github.com/maxonstage01-debug/HW-calculator/actions/workflows/calculator.yml/badge.svg)](https://github.com/maxonstage01-debug/HW-calculator/actions/workflows/calculator.yml)

Калькулятор принимает два числа и название операции по HTTP и возвращает результат в формате JSON. Поддерживаются сложение, вычитание, умножение, деление и остаток от деления.

## Используемые технологии

- Python 3.12 и FastAPI для реализации API, pytest для тестов.
- Docker и Docker Compose для сборки и запуска.
- GitHub Actions для автоматической проверки и выпуска новых версий.
- Semgrep и Trivy для проверки кода и пакетов в образе.

## Запуск

Нужны Docker с поддержкой Linux-контейнеров и Docker Compose.

```sh
git clone https://github.com/maxonstage01-debug/HW-calculator.git
cd HW-calculator
docker compose up -d --build --wait
docker compose ps
```

Откройте [интерактивную документацию](http://127.0.0.1:8000/docs) и выберите **POST /calculate → Try it out**. Для проверки версии откройте [GET /health](http://127.0.0.1:8000/health). Остановка — `docker compose down`.

## Пример запроса

Пример для Bash или PowerShell 7 с curl:

```sh
curl -sS http://127.0.0.1:8000/calculate -H 'Content-Type: application/json' -d '{"operation":"modulo","a":17,"b":5}'
```

Ответ с HTTP 200 — `{"result":2.0}`.

| operation | Вычисление | Для a = 17 и b = 5 |
| --- | --- | ---: |
| add | a + b | 22 |
| subtract | a − b | 12 |
| multiply | a × b | 85 |
| divide | a / b | 3.4 |
| modulo | a % b по правилам Python | 2 |

Все три поля обязательны. Строки вместо чисел, логические значения, лишние поля, неизвестная операция, нулевой делитель и нечисловой или бесконечный результат дают HTTP 422. Для вычислений используется тип float, поэтому возможна погрешность округления.

## Тесты

Из корня проекта в отдельном окружении Python 3.12:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Как работает CI/CD

При каждом push [GitHub Actions](.github/workflows/calculator.yml) запускает тесты, собирает Docker-образ и проверяет работу контейнера. Для этого пайплайн сверяет версию из GET /health с SHA коммита и проверяет, что при умножении 6 на 7 калькулятор возвращает 42. При локальной сборке версия по умолчанию — dev.

После успешной проверки ветки main в [GitHub Releases](https://github.com/maxonstage01-debug/HW-calculator/releases) появляются архив образа и его контрольная сумма SHA-256. Чтобы запустить готовый образ, скачайте image.tar.gz, освободите порт 8000 и выполните команды в папке с архивом.

```sh
docker load -i image.tar.gz
docker run --rm -p 127.0.0.1:8000:8000 calculator:ci
```

## Проверка безопасности и результаты

Semgrep проверяет app.py по [трём правилам](.semgrep.yml). Trivy ищет известные уязвимости в пакетах ОС и Python внутри образа. Отчёты в формате JSON доступны в [истории запусков](https://github.com/maxonstage01-debug/HW-calculator/actions) в разделе **Artifacts → security-reports** выбранного запуска.

[Сравнение двух сборок и время ответа API](ANALYSIS.md)
