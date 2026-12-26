# Ekam AI – Natural Language Database Assistant

Ekam AI is an AI-powered PostgreSQL assistant that allows users to interact with their databases using natural language instead of writing SQL queries manually.

Users can ask questions in simple English, and the system generates SQL, validates it, executes it safely, and returns understandable answers. Requests requiring human assistance are transferred through a handoff mechanism.

## Features

- **Dynamic Database Connection:** Connects to PostgreSQL databases at runtime.
- **Automatic Schema Discovery:** Discovers tables, columns, data types, primary keys, and foreign keys.
- **Natural Language to SQL:** Converts user questions into SQL using Google Gemini.
- **SQL Validation:** Validates generated SQL and blocks unsafe database operations.
- **Read-Only Execution:** Executes queries in read-only transactions.
- **Conversation Sessions:** Maintains conversation history using session IDs.
- **Human Handoff:** Transfers sensitive, ambiguous, or unsupported requests to human support.
- **FastAPI Backend:** Provides REST APIs for database connection and chat.

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- Google Gemini API
- SQLGlot
- Psycopg
- Uvicorn
- python-dotenv

## Project Structure

```text
Ekam_bot/
│
├── main.py
├── schema_discovery.py
├── sql_generator.py
├── load_data.py
├── check_setup.py
├── pyproject.toml
├── uv.lock
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/lubhavannarwani-rgb/ekam_bot.git
cd ekam_bot

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file:

```env
LLM_API_KEY=your_gemini_api_key
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
LLM_MODEL=your_supported_gemini_model
DATABASE_URL=your_practice_database_url
ALLOWED_DB_HOSTS=
```

Never commit API keys or database credentials.

### 4. Run the application

```bash
uv run uvicorn main:app --reload
```

Application URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

### 1. Connect Database

**POST** `/connect`

Request:

```json
{
  "db_url": "postgresql://username:password@localhost:5432/database_name"
}
```

Response:

```json
{
  "source_id": "generated-source-id",
  "message": "Database connected successfully"
}
```

### 2. Chat with Database

**POST** `/chat`

Request:

```json
{
  "source_id": "generated-source-id",
  "session_id": "user-session-01",
  "message": "Show the total number of customers."
}
```

Response:

```json
{
  "answer": "The total number of customers is 700.",
  "handoff": false
}
```

## Security

- SQL queries are validated before execution.
- Database transactions are configured as read-only.
- Unsafe SQL operations are blocked.
- Sensitive data requests can be transferred to human support.
- Database credentials and API keys must be kept private.

**Important:** Use a database account with only the necessary read permissions. This project is a prototype and requires additional security hardening before production use.

## Deployment

Deployment URL: **[Add your deployed API URL here]**

API Documentation: **[Add your deployed /docs URL here]**

Demo Video: **[Add your demo video link here]**

## Author

Developed as part of the Ekam AI Build Sprint.
