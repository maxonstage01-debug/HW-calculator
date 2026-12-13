# HW-calculator

[![Проверки и сборка](https://github.com/maxonstage01-debug/HW-calculator/actions/workflows/calculator.yml/badge.svg)](https://github.com/maxonstage01-debug/HW-calculator/actions/workflows/calculator.yml)

REST API для арифметики на Python 3.12 и FastAPI. Версия сервиса совпадает с SHA коммита при сборке в GitHub Actions. Локально по умолчанию используется `dev`.

## Запуск

Нужны Docker с поддержкой Linux-контейнеров и Docker Compose.

```sh
git clone https://github.com/maxonstage01-debug/HW-calculator.git
cd HW-calculator
docker compose up -d --build --wait
docker compose ps
```

Откройте [интерактивную документацию](http://127.0.0.1:8000/docs) и выберите **POST /calculate → Try it out**. Для проверки версии откройте [GET /health](http://127.0.0.1:8000/health). Остановка — `docker compose down`.

## Запрос и ответ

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

Все три поля обязательны. Строки вместо чисел, логические значения, лишние поля, неизвестная операция, нулевой делитель и нечисловой или бесконечный результат дают HTTP 422. Вычисления используют float с округлением, характерным для двоичной арифметики. Сервис предназначен для учебных примеров.

## Проверка изменений

Из корня проекта в отдельном окружении Python 3.12:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Каждый push запускает [пайплайн](.github/workflows/calculator.yml). Он проверяет API, собирает образ, запускает контейнер и сравнивает поле version с SHA. Затем отправляет контрольный запрос 6 × 7. Semgrep проверяет исходный код, Trivy анализирует пакеты собранного образа. JSON-отчёты доступны в разделе **Actions → запуск → Artifacts → security-reports**.

Для main после проверок отдельное задание публикует проверенный образ и SHA-256 в [GitHub Releases](https://github.com/maxonstage01-debug/HW-calculator/releases). В каждый выпуск входит image.tar.gz. Для запуска скачайте его и выполните docker load -i image.tar.gz, затем docker run --rm -p 127.0.0.1:8000:8000 calculator:ci при свободном порте. Локальный контейнер обновляется отдельно командой `docker compose up -d --build --wait` после получения изменений. Для воспроизведения конкретной версии можно задать APP_VERSION равной выводу `git rev-parse HEAD` перед сборкой.

[История запусков](https://github.com/maxonstage01-debug/HW-calculator/actions) · [Правила Semgrep](.semgrep.yml)


## Результаты

[Сравнение двух сборок, анализ Semgrep и Trivy, улучшения и измерение времени ответа](ANALYSIS.md)
