# Note MCP Server

MCP (Model Context Protocol) сервис для AI агентов с возможностью создания заметок и семантического поиска через RAG (Retrieval-Augmented Generation).

## Возможности

- **Создание заметок** с метаданными (теги, тема, источник)
- **Семантический поиск** через векторное хранилище ChromaDB
- **MCP Tools** для AI агентов: CRUD операции с заметками
- **MCP Resources** для доступа к заметкам по URI

## Стек

| Компонент | Технология |
|-----------|-----------|
| MCP фреймворк | FastMCP |
| Векторное хранилище | ChromaDB |
| Embeddings | OpenRouter / NVIDIA |
| Метаданные | SQLite |
| Контейнеризация | Docker Compose |

## Структура проекта

```
ragmcp/
├── app/
│   ├── server.py          # FastMCP entry point
│   ├── config.py          # конфигурация из env
│   ├── tools.py           # MCP tools (CRUD)
│   ├── resources.py       # MCP resources
│   ├── embeddings.py      # OpenRouter/NVIDIA client
│   ├── storage.py         # SQLite CRUD
│   └── vectorstore.py     # ChromaDB client
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
└── .env.example
```

## Установка и запуск

### 1. Клонировать репозиторий

```bash
git clone <repo-url>
cd ragmcp
```

### 2. Настроить переменные окружения

```bash
cp .env.example .env
```

Отредактировать `.env` и указать `OPENROUTER_API_KEY`.

### 3. Запустить через Docker Compose

```bash
docker compose up --build
```

Сервисы:
- **MCP Server**: `http://localhost:8000` (SSE transport)
- **ChromaDB**: `http://localhost:8001`

## Использование

### MCP Tools

AI агенты могут использовать следующие инструменты:

#### `create_note`
Создать заметку и проиндексировать её для поиска.

```python
create_note(
    content="Текст заметки",
    tags=["tag1", "tag2"],
    topic="Тема",
    source="Источник"
)
```

#### `search_notes`
Семантический поиск заметок через RAG.

```python
search_notes(
    query="Поисковый запрос",
    top_k=5,
    tag="опциональный фильтр по тегу",
    topic="опциональный фильтр по теме"
)
```

#### `list_notes`
Список заметок с фильтрацией.

```python
list_notes(
    tag="опциональный тег",
    topic="опциональная тема",
    limit=50,
    offset=0
)
```

#### `get_note`
Получить заметку по ID.

```python
get_note(note_id="uuid")
```

#### `update_note`
Обновить заметку (переиндексируется автоматически).

```python
update_note(
    note_id="uuid",
    content="новый текст",
    tags=["новые", "теги"],
    topic="новая тема",
    source="новый источник"
)
```

#### `delete_note`
Удалить заметку.

```python
delete_note(note_id="uuid")
```

### MCP Resources

Доступ к заметкам через URI:

- `notes://all` — все заметки
- `notes://tag/{tag}` — заметки по тегу
- `notes://topic/{topic}` — заметки по теме
- `notes://{id}` — конкретная заметка

## Конфигурация

Переменные окружения (`.env`):

```env
OPENROUTER_API_KEY=your-api-key-here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
EMBEDDING_MODEL=nvidia/llama-3.2-nemotron-embed-1b-v2

CHROMA_HOST=chromadb
CHROMA_PORT=8000
CHROMA_COLLECTION=notes

DATA_DIR=/data
SQLITE_DB=notes.db
```

## Лицензия

MIT
