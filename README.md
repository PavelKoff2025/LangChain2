# LangChain2

Маркетинговый агент на [LangChain](https://www.langchain.com/): экспресс-разбор ниши по запросу — ЦА, конкуренты, каналы и пробелы в данных.

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img alt="LangChain" src="https://img.shields.io/badge/LangChain-1.x-1C3C3C?style=for-the-badge">
  <img alt="OpenAI" src="https://img.shields.io/badge/OpenAI-GPT--4o--mini-412991?style=for-the-badge&logo=openai&logoColor=white">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge">
</p>

---

## About

Учебный агент для маркетинга. На запрос вроде «разбери нишу онлайн-курсов португальского в Москве» он не отвечает «из головы»: вызывает свой tool, собирает сниппеты из поиска и опирается только на них. Если цифр рынка нет в источниках — так и пишет.

Репозиторий: [PavelKoff2025/LangChain2](https://github.com/PavelKoff2025/LangChain2)

| | |
|---|---|
| **Задача** | экспресс-анализ ниши рынка |
| **Стек** | Python 3.11, LangChain, OpenAI, Deep Agents |
| **Свой tool** | `analyze_market_niche` |
| **Лицензия** | MIT |

---

## Что делает агент

1. Принимает вопрос в терминале (с памятью диалога).
2. Если речь про нишу, ЦА, конкурентов или каналы — вызывает `analyze_market_niche`.
3. Tool ищет открытые источники и возвращает сырьё: игроки, офферы, каналы, пробелы.
4. Агент собирает читаемый ответ со структурированными полями `summary` и `confidence`.

```
Вопрос: разбери нишу онлайн-курсы португальского для взрослых в Москве

### Целевая аудитория
...
### Конкуренты
1. ...
### Рекламные каналы
...
### Пробелы в данных
...

Уверенность: 0.8
```

---

## Tools

| Tool | Зачем |
|---|---|
| `analyze_market_niche` | маркетинговый разбор ниши по запросу (поиск + черновик анализа) |
| `fetch_text_from_url` | загрузка текста страницы по URL |

Цифры рынка, доли и бюджеты агент не выдумывает: только то, что есть в результатах tool.

---

## Как устроено

```
запрос
  → LangChain agent (gpt-4o-mini)
      → analyze_market_niche / fetch_text_from_url
      → память диалога (InMemorySaver)
      → ответ: summary + confidence
```

| Файл | Роль |
|---|---|
| `main.py` | агент, чат, печать ответа |
| `tools.py` | свои tools |
| `prompts.py` | системный промпт |
| `schemas.py` | формат ответа |
| `docs/frameworks-marketing.md` | сравнение LangChain / LlamaIndex / Haystack / Semantic Kernel |

---

## Быстрый старт

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Создай `.env` (файл не коммитится):

```bash
cp .env.example .env
```

```
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=https://api.openai.com/v1
```

Запуск:

```bash
python main.py
```

Пустая строка или Ctrl+C — выход из чата.

```bash
python main.py gatsby   # демо из LangChain quickstart, много токенов
```

---

## Пример запросов

- Что такое маркетинговая ниша?
- Разбери нишу: онлайн-курсы английского для взрослых в России
- Нужен экспресс-анализ стоимости м² ИЖС из газобетона в МО

---

## Лицензия

Проект распространяется под лицензией [MIT](LICENSE).
