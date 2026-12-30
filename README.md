# FastAPI - TODO App

A small REST API for managing TODO items, built with [FastAPI](https://fastapi.tiangolo.com/), [SQLAlchemy](https://www.sqlalchemy.org/) and SQLite.

This is an educational project based on the lessons of the Udemy course "[FastAPI - The Complete Course 2027 (Beginner + Advanced)](https://dxc.udemy.com/course/fastapi-the-complete-course/learn/lecture/29025340#overview)".

## Features

- Create, read, update and delete TODO items through a JSON REST API
- Fetch all TODOs or a single TODO by its ID
- Request validation with Pydantic (title/description length, priority range, positive IDs)
- Automatic interactive API documentation (Swagger UI and ReDoc)
- SQLite storage with tables created automatically on startup

## Tech Stack

| Area            | Technology                                   |
|-----------------|----------------------------------------------|
| Language        | Python 3.13 (`requires-python >=3.13`)       |
| Web framework   | FastAPI (with `fastapi[standard]`)           |
| ORM             | SQLAlchemy 2.x                               |
| Validation      | Pydantic (bundled with FastAPI)              |
| Database        | SQLite (`src/todos_app.db`)                      |
| Package manager | [uv](https://docs.astral.sh/uv/)             |

## Project Structure

```text
FastAPI_TODOs/
├── pyproject.toml        # Project metadata and dependencies
├── uv.lock               # Locked dependency versions
├── .python-version       # Python version for uv (3.13)
├── src/
│   ├── main.py           # FastAPI app and API endpoints
│   ├── models.py         # SQLAlchemy models (Todo, User) and Pydantic request model (TodosRequest)
│   ├── database.py       # Engine, session factory and declarative Base
│   ├── todos_app.db          # SQLite database file (created/used at runtime)
│   └── fastapi_todos/
│       └── __init__.py   # Package entry point (placeholder `main()`)
```

## Data Model

**`todos` table (`Todo`)**

| Column       | Type     | Notes                                        |
|--------------|----------|----------------------------------------------|
| `id`         | Integer  | Primary key                                  |
| `title`      | String   | Required                                     |
| `description`| String   |                                              |
| `priority`   | Integer  | Validated in the request: 1–5                |
| `completed`  | Boolean  | Defaults to `False`                          |
| `created_at` | DateTime | Set on creation                              |
| `updated_at` | DateTime | Set on update                                |
| `created_by` | String   | Defaults to `"User"`                         |
| `updated_by` | String   |                                              |
| `user_id`    | Integer  | Foreign key to `users.id`                    |

**`users` table (`User`)** is defined with first name, last name, email, username, password and audit columns. It is created at startup, but no endpoints use it yet.

## API Endpoints

| Method   | Path             | Description                              | Success | Errors |
|----------|------------------|------------------------------------------|---------|--------|
| `GET`    | `/`              | Hello-world health check                 | 200     | —      |
| `GET`    | `/todos`         | List all TODOs                           | 200     | 404 if none exist |
| `GET`    | `/todos/{todo_id}` | Get one TODO by ID                     | 200     | 404 if not found  |
| `POST`   | `/todos/create`  | Create a TODO                            | 201     | 422 on invalid body |
| `PUT`    | `/todos/{todo_id}` | Replace a TODO's fields                | 204     | 404 if not found, 422 on invalid body |
| `DELETE` | `/todos/{todo_id}` | Delete a TODO                          | 204     | 404 if not found  |

`todo_id` must be greater than 0.

### Request body (create and update)

```json
{
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "priority": 3,
  "completed": false,
  "created_at": "2026-12-30T10:00:00",
  "updated_at": "2026-12-30T10:00:00",
  "created_by": "User",
  "updated_by": "User",
  "user_id": 1
}
```

Validation rules:

- `title`: at least 3 characters
- `description`: 3–100 characters
- `priority`: integer from 1 to 5
- `completed`: boolean, defaults to `false`
- `user_id`: integer greater than 0
- `created_at`, `updated_at`, `updated_by`: required

## Getting Started

### Prerequisites

- Python 3.13
- [uv](https://docs.astral.sh/uv/getting-started/installation/)

### Installation

```bash
# From the project root
uv sync
```

### Running the application

The modules import each other by plain name (for example `from database import ...`), and the SQLite path is relative to the working directory. Run the server from the `src` folder:

```bash
cd src
uv run fastapi dev main.py
```

Then open:

- API root: http://127.0.0.1:8000/
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### Example usage

```bash
# Create a TODO
curl -X POST http://127.0.0.1:8000/todos/create \
  -H "Content-Type: application/json" \
  -d '{"title":"Learn FastAPI","description":"Finish the course","priority":2,"completed":false,"created_at":"2026-12-30T10:00:00","updated_at":"2026-12-30T10:00:00","created_by":"User","updated_by":"User","user_id":1}'

# List all TODOs
curl http://127.0.0.1:8000/todos

# Get TODO with ID 1
curl http://127.0.0.1:8000/todos/1

# Delete TODO with ID 1
curl -X DELETE http://127.0.0.1:8000/todos/1
```

## Known Issues and Limitations

- **Typos in `TodosRequest.created_by`** (`src/models.py`): the field uses `min_lenght` and `efault` instead of `min_length` and `default`, so its length check and default value are not applied.
- **`created_at` default is evaluated once** at import time (`datetime.now()` instead of a callable), so every row gets the server start time.
- **`POST /todos/create` returns no body** and does not return the created item.
- **`PUT` and `DELETE` return 204**, and the TODO's `user_id` is not checked against the `users` table (SQLite does not enforce foreign keys by default).
- **No authentication or authorization**: anyone who can reach the server can read, change or delete any TODO.
- **Legacy SQLAlchemy calls**: `Query.get()` is deprecated in SQLAlchemy 2.x in favor of `Session.get()`.
- **`GET /todos` returns 404 when the list is empty** rather than an empty list.
- **Packaging entry point is a placeholder**: `fastapi-todos` prints a greeting and does not start the server.
- **The `users` table has no API**, so users cannot be created through the app yet.

## Development Notes

- Dependencies are managed in `pyproject.toml`; `uv.lock` pins exact versions, so keep it committed for reproducible installs.
- The database file `src/todos_app.db` is git-ignored (`*.db`). Delete it to start with an empty database; tables are recreated on the next start.
- Ruff is used locally (`.ruff_cache/` is present), but no lint configuration is committed.
