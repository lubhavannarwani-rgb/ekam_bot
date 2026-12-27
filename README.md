# Ekam AI – Natural Language Database Assistant

Ekam AI is a FastAPI-based application that allows users to interact with PostgreSQL databases using natural language. It converts questions into SQL queries, validates them, executes them safely, and generates understandable answers using Google Gemini.

## Features

- **Dynamic Database Connection:** Connect to PostgreSQL databases at runtime.
- **Schema Discovery:** Automatically discovers tables, columns, primary keys, and foreign keys.
- **Natural Language to SQL:** Converts user questions into SQL queries using Gemini.
- **SQL Validation:** Uses SQLGlot to validate queries and restrict unsafe operations.
- **Read-Only Execution:** Executes database queries in read-only transactions.
- **Conversation History:** Supports session-based follow-up questions.
- **Human Handoff:** Escalates sensitive and unsupported requests.

## Tech Stack

Python, FastAPI, PostgreSQL, Google Gemini API, SQLGlot, Psycopg, Uvicorn, and UV.

## Installation

Clone the repository:

```bash
git clone https://github.com/lubhavannarwani-rgb/ekam_bot.git
cd ekam_bot
uv sync
```

Create a `.env` file using `.env.example` and configure your API credentials and local practice database.

## Run Locally

```bash
uv run uvicorn main:app --reload
```

Open the API documentation:

`http://127.0.0.1:8000/docs`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/connect` | Connects to a PostgreSQL database and discovers its schema. |
| POST | `/chat` | Answers natural-language questions about the connected database. |

## Configuration

Required environment variables:

- `LLM_API_KEY`
- `LLM_BASE_URL`
- `LLM_MODEL`

`DATABASE_URL` is used by the local setup checker. `ALLOWED_DB_HOSTS` is optional.

## Security

- Use read-only database credentials.
- Never commit `.env` files or expose API keys.
- Additional security hardening is required before production use.

## Project Links

- **GitHub Repository:** https://github.com/lubhavannarwani-rgb/ekam_bot
- **Live API:** https://ekam-bot-bb9p.onrender.com
- **API Documentation:** https://ekam-bot-bb9p.onrender.com/docs
- **Demo Video:** https://drive.google.com/file/d/1iBK7Jk75pVc5ifB32QfEsuUHVsPPGrFf/view?usp=sharing
