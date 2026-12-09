[README (2).md](https://github.com/user-attachments/files/36090877/README.2.md)
# DiamondBot – AI-Powered Company Chatbot

An AI-powered company information assistant built for **LD Rajani**. The application combines a web-based chat interface with a Python backend and a natural-language SQL agent, allowing authorized company users to ask questions about information stored in a PostgreSQL database.

The assistant uses **Llama 3.3 70B Versatile through the Groq API** and LangChain's SQL agent tooling to translate natural-language questions into database lookups and present the results in a conversational format. The interface supports English, Hindi, and Gujarati.

> **Important:** This repository contains an application prototype. The current login implementation is a client-side demonstration and should not be treated as production-grade authentication. Review the security notes before deploying or connecting it to real company data.

---

## Features

- **Natural-language company queries:** Ask questions without writing SQL.
- **Database-grounded answers:** Company-data questions are routed to a SQL agent that queries the configured PostgreSQL database.
- **Multiple languages:** Select English, Hindi, or Gujarati for responses.
- **Conversational handling:** Short greetings and general conversational messages are handled separately from database questions.
- **Company-focused assistant instructions:** The agent is instructed not to invent employee or company information and to state when information cannot be found.
- **Web chat interface:** Login screen, chat view, suggested prompts, typing indicator, profile display, and language selector.
- **Human-readable responses:** Results are formatted as conversational answers rather than displaying raw SQL output.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript, Tailwind CSS (CDN), Jinja2 templates |
| Backend | Python, FastAPI, Uvicorn |
| LLM | Llama 3.3 70B Versatile |
| LLM API | Groq API, accessed through `langchain-openai` |
| Agent framework | LangChain, `langchain-community` |
| Database | PostgreSQL |
| Database access | SQLAlchemy / LangChain `SQLDatabase`, psycopg2 |
| Configuration | `python-dotenv` |

## How It Works

1. A user opens the web application and enters a question in the chat interface.
2. The frontend sends the question and selected language to the backend using `POST /api/chat`.
3. FastAPI passes the question to the `ask_question()` function in `backend/sql_agent.py`.
4. Short greetings and supported conversational messages are handled directly by the language model.
5. Company-data questions are passed to the LangChain SQL agent. The agent uses the configured PostgreSQL connection to inspect/query the database.
6. The model converts the retrieved information into a readable answer in the selected language.
7. FastAPI returns the answer as JSON, and the browser displays it in the chat.

### Architecture

```mermaid
flowchart TD
    A[User] --> B[HTML / JavaScript Chat Interface]
    B -->|POST /api/chat| C[FastAPI Backend]
    C --> D{Message type}
    D -->|Greeting / general message| E[Groq API - Llama 3.3 70B]
    D -->|Company data question| F[LangChain SQL Agent]
    F --> G[PostgreSQL Database]
    G --> F
    F --> E
    E --> H[Formatted response]
    H --> C
    C -->|JSON response| B
```

## Project Structure

```text
AI-powered-chatbot/
├── backend/
│   ├── __init__.py
│   ├── config.py          # Loads database URL and Groq API key
│   ├── database.py        # PostgreSQL SQLDatabase connection helper
│   ├── main.py            # FastAPI app, page routes, and chat endpoints
│   ├── sql_agent.py       # LLM setup, SQL agent, prompts, and routing
│   └── requirements.txt   # Python dependencies
│
└── templates/
    ├── login.html         # Login page
    └── chatbot.html       # Chat interface
```

The database schema and database seed data are not included in this project archive. The application expects a PostgreSQL database to already exist and to contain the company tables that the SQL agent needs to query.

## Prerequisites

- Python 3.10 or newer (use a version compatible with the installed LangChain and dependency releases).
- PostgreSQL database and connection details.
- A Groq API key.
- Internet access for the Groq API and the frontend's CDN-hosted assets/fonts.

## Setup and Run

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/<your-repository>.git
cd <your-repository>
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, you can run the environment's Python and pip executables directly, or use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Configure environment variables

Create a file named `.env` inside the `backend/` directory:

```env
DATABASE_URL=postgresql://<username>:<password>@<host>:<port>/<database>
GROOQ_API_KEY=<your_groq_api_key>
```

**Configuration note:** The current source code spells the environment variable `GROOQ_API_KEY` (with the extra `O`) in both `backend/config.py` and `backend/sql_agent.py`. Keep that exact spelling unless you update the source code consistently.

Do not commit your `.env` file or put real credentials in the README.

### 5. Start the application

From the repository root:

```bash
cd backend
uvicorn main:app --reload --host 127.0.0.1 --port 8001
```

Or run the module's startup script:

```bash
python main.py
```

The application is configured to run locally at:

- Login page: `http://127.0.0.1:8001/`
- Chat page: `http://127.0.0.1:8001/chatbot`
- Chat API: `http://127.0.0.1:8001/api/chat`

Open the login page in a browser. After the demonstration login flow, the interface navigates to the chatbot page.

## API Reference

### `GET /`

Returns the login page.

### `GET /chatbot`

Returns the chatbot interface.

### `POST /api/chat`

Accepts a question and an optional language code.

**Request body:**

```json
{
  "question": "How many employees are in the company?",
  "language": "en"
}
```

Supported language codes:

| Code | Language |
|---|---|
| `en` | English |
| `hi` | Hindi |
| `gu` | Gujarati |

**Example response:**

```json
{
  "response": "Answer generated from the configured company database.",
  "answer": "Answer generated from the configured company database."
}
```

The actual response content depends on the database records and the question. The backend currently returns both `response` and `answer` fields for compatibility with the frontend.

The endpoint is also available at `POST /chat`.

## Database Information

The SQL agent is configured to connect to the PostgreSQL `public` schema and uses LangChain's `SQLDatabase` utility. Its prompt describes company information such as:

- Employees
- Salaries
- Departments and designations
- Attendance and leave
- Projects
- Inventory
- Performance
- Training records

These are the information categories described in the agent instructions; the supplied project archive does **not** include SQL schema creation scripts, migrations, or seed data. You must configure a database with the relevant tables before company-data questions can be answered reliably.

For safety, connect the application using a dedicated **read-only PostgreSQL user** restricted to only the tables/views the assistant needs. Do not use a database owner or superuser account.

## Current Limitations and Security Considerations

The following points are important when treating this project as more than a local demonstration:

1. **Demo login only:** The login credentials are checked in browser-side JavaScript. This is not secure authentication; client-side code can be inspected or modified. Move authentication to the backend and use secure, server-validated sessions before deployment.
2. **Chat route is not protected:** The `/chatbot` page and chat API do not currently enforce an authenticated user session or role-based access control.
3. **Secrets must stay private:** Store the database URL and Groq API key in environment variables. Remove any committed credentials or password files from the repository, rotate any credentials that may already have been exposed, and add `.env` and secret files to `.gitignore`.
4. **SQL-agent permissions:** A natural-language SQL agent can issue database queries. Use a restricted read-only database account, limit accessible schemas/tables, and validate the agent's behavior before using sensitive data.
5. **Sensitive company information:** Employee, salary, attendance, and performance data should only be exposed to approved users. Add authorization, auditing, and data-minimization controls.
6. **Error handling:** The chat endpoint currently catches exceptions and returns a generic response. Add structured server-side logging and appropriate HTTP error codes for production.
7. **Frontend output handling:** Chat messages are inserted into the page using HTML string interpolation. Escape or safely render user/model content to reduce cross-site scripting (XSS) risk.
8. **No automated tests are included:** Add unit, integration, API, and database-permission tests before production use.
9. **External assets:** The templates load Tailwind CSS and Google Fonts from external CDNs, so the interface requires network access for those assets.

## Future Improvements

- Implement backend authentication, secure sessions, password hashing, and role-based access.
- Add database schema/migration and sample-data scripts with synthetic records.
- Add a read-only database role and allowlist the tables/views available to the agent.
- Add query validation, SQL safety controls, and audit logs.
- Add automated tests for API endpoints, language selection, greeting detection, and database question handling.
- Improve conversation history and multi-turn context management.
- Add rate limiting, request validation, and production-grade logging.
- Add deployment configuration, environment-specific settings, and monitoring.
- Add screenshots or a short demo GIF to document the user interface.

## Contributing

Contributions and suggestions are welcome. For significant changes, open an issue first to discuss the proposed update.

1. Fork the repository.
2. Create a feature branch.
3. Make and test your changes.
4. Submit a pull request with a clear description.

## License

No license file was included in the supplied project archive. Add a `LICENSE` file before presenting this repository as open source. Until then, the project should be treated as having no explicitly granted open-source license.

---

**Built with Python, FastAPI, LangChain, Groq, Llama 3.3, and PostgreSQL.**
