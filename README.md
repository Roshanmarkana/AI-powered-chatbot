[README_DIAMOND_BOT.md](https://github.com/user-attachments/files/36138116/README_DIAMOND_BOT.md)
# DIAMOND BOT – AI-Powered Company Assistant

An AI-powered company information assistant for Diamond Bot. Authorized users can ask questions in natural language and receive conversational answers grounded in records stored in a PostgreSQL database.

The application uses **FastAPI**, **LangChain SQL Agent**, **Llama 3.3 70B Versatile through the Groq API**, and **PostgreSQL**. The chat interface supports **English, Hindi, and Gujarati**.

> **Project status:** This repository is a working prototype with server-side login, protected chat endpoints, SQL safety checks, and automated tests. It is not yet a production-ready system for confidential company data. Review the security limitations below before deployment.

---

## Features

- **Natural-language company queries:** Users can ask company-data questions without writing SQL.
- **Database-grounded answers:** Company-related questions are routed to a LangChain SQL agent that queries PostgreSQL.
- **Multilingual responses:** English, Hindi, and Gujarati are supported.
- **Separate conversational routing:** Greetings and basic conversational messages are handled by the LLM without querying the company database.
- **Server-side authentication:** Login credentials are checked by the FastAPI backend.
- **Password hashing:** Passwords can be stored as PBKDF2-HMAC-SHA256 hashes.
- **Signed session cookies:** Authenticated sessions use an HMAC-SHA256 signed token stored in an HttpOnly cookie.
- **Protected pages and chat APIs:** The chatbot page and chat endpoints require an authenticated session.
- **Read-only SQL safeguards:** SQL validation and a read-only SQL database wrapper are included.
- **Optional table allowlisting:** Database tables available to the SQL agent can be restricted through configuration.
- **Rate limiting:** Login and chat requests are rate-limited using an in-memory sliding-window limiter.
- **Conversation context:** A bounded in-memory history is maintained per session.
- **Health endpoint:** Reports database, LLM configuration, and authentication configuration status.
- **Audit and application logging:** Login and chat activity are logged.
- **Synthetic database setup:** SQL scripts provide a sample company schema and demonstration records.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript, Jinja2 templates |
| Styling and UI assets | Tailwind CSS CDN, Google Fonts, Material Symbols |
| Backend | Python, FastAPI, Uvicorn |
| LLM | Llama 3.3 70B Versatile |
| LLM API | Groq API through `langchain-openai` |
| Agent framework | LangChain, `langchain-community`, `langchain-core` |
| Database | PostgreSQL |
| Database access | SQLAlchemy, LangChain `SQLDatabase`, psycopg2 |
| Validation | Pydantic |
| Configuration | `python-dotenv` |
| Tests | pytest, HTTPX |

---

## Architecture and Request Flow

1. A user opens the login page.
2. The browser sends credentials to `POST /api/auth/login`.
3. FastAPI checks the credentials against server-configured user records.
4. On successful login, the backend creates a signed session token and sets it in an HttpOnly cookie.
5. The authenticated user opens the chatbot page and submits a question.
6. The frontend sends the question and selected language to `POST /api/chat`.
7. FastAPI verifies the session, validates the request, applies rate limiting, and loads the recent conversation history.
8. The question router sends greetings and supported conversational messages directly to the Groq-hosted LLM.
9. Company-data questions are passed to the LangChain SQL agent. The agent inspects the database schema and uses the configured read-only database wrapper.
10. The answer is returned to the frontend and the recent conversation is kept in the server's in-memory session history.

### Architecture diagram

```mermaid
flowchart TD
    A[User] --> B[HTML / JavaScript Chat Interface]
    B --> C[FastAPI]
    C --> D[Session Authentication]
    D --> E{Question Type}
    E -->|Greeting / general message| F[Groq API - Llama 3.3]
    E -->|Company data question| G[LangChain SQL Agent]
    G --> H[SQL validation and read-only wrapper]
    H --> I[PostgreSQL]
    I --> H
    H --> G
    G --> F
    F --> J[Formatted response]
    J --> C
    C --> K[Chat Interface]
```

---

## Project Structure

```text
AI-CHATBOT FOR COMPANY/
├── backend/
│   ├── __init__.py
│   ├── auth.py                 # Password hashing, user lookup, signed sessions
│   ├── config.py               # Environment configuration and settings
│   ├── database.py             # Database connection, SQL validation, read-only wrapper
│   ├── main.py                 # FastAPI routes, authentication, chat API, rate limiting
│   ├── sql_agent.py            # LLM setup, routing, SQL agent and prompts
│   ├── requirements.txt        # Runtime dependencies
│   └── requirements-dev.txt    # Test dependencies
├── sql/
│   ├── schema_and_seed.sql     # Synthetic PostgreSQL schema and sample records
│   └── readonly_role.sql       # Example restricted PostgreSQL role setup
├── templates/
│   ├── login.html              # Login page
│   └── chatbot.html            # Chat interface
├── tests/
│   ├── test_api.py
│   ├── test_auth.py
│   ├── test_config.py
│   ├── test_sql_agent.py
│   └── test_sql_safety.py
└── README.md
```

---

## Prerequisites

- Python 3.10 or newer, compatible with the installed dependencies.
- PostgreSQL.
- A Groq API key.
- Internet access for the Groq API and frontend CDN assets.

---

## Setup and Run

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd "AI-CHATBOT FOR COMPANY"
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

Runtime dependencies:

```bash
pip install -r backend/requirements.txt
```

For development and tests:

```bash
pip install -r backend/requirements-dev.txt
```

### 4. Create the PostgreSQL database

Create a PostgreSQL database for the application (the sample role script uses the database name `ldrajani`).

Run the included schema and synthetic seed data script against that database:

```bash
psql -U <postgres_user> -d ldrajani -f sql/schema_and_seed.sql
```

The SQL file creates these tables:

- `departments`
- `designations`
- `employees`
- `salaries`
- `attendance`
- `leave_records`
- `projects`
- `inventory`
- `performance`
- `training_records`

The seed records are synthetic demonstration data. They are not actual company records.

### 5. Configure environment variables

Create `backend/.env` (or a root `.env`) and configure the application. Example:

```env
DATABASE_URL=postgresql://<username>:<password>@<host>:<port>/ldrajani
GROQ_API_KEY=<your_groq_api_key>

# Use a long, randomly generated secret in every persistent deployment.
SESSION_SECRET=<long-random-secret>
SESSION_TTL_SECONDS=28800
COOKIE_SECURE=false

# Configure the exact tables the agent is allowed to inspect/query.
ALLOWED_TABLES=departments,designations,employees,salaries,attendance,leave_records,projects,inventory,performance,training_records

# Optional application settings
LLM_MODEL=llama-3.3-70b-versatile
SQL_TOP_K=10
SQL_STATEMENT_TIMEOUT_MS=15000
MAX_QUESTION_LENGTH=2000
RATE_LIMIT_REQUESTS=30
RATE_LIMIT_WINDOW_SECONDS=60
CHAT_HISTORY_MAX_TURNS=6
HOST=127.0.0.1
PORT=8001
LOG_LEVEL=INFO
```

The configuration accepts both `GROQ_API_KEY` and the legacy spelling `GROOQ_API_KEY`. Prefer `GROQ_API_KEY`.

#### Configure login users

Users are loaded from server-side configuration. You can use `AUTH_USERS_JSON`, `AUTH_USERS_FILE`, or the single-admin settings.

Example `AUTH_USERS_JSON` value:

```json
[
  {
    "email": "admin@example.com",
    "name": "Administrator",
    "role": "Executive",
    "password_hash": "<PBKDF2-SHA256-hash>"
  }
]
```

Generate a password hash using the included helper:

```bash
python -m backend.auth --hash-password
```

Run that command from the repository root. Copy the generated hash into the user configuration. The authentication module also accepts a plaintext `password` field and hashes it while loading the configuration; using a precomputed `password_hash` is preferable.

Alternatively, configure one administrator using:

```env
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD_HASH=<PBKDF2-SHA256-hash>
ADMIN_NAME=Administrator
ADMIN_ROLE=Executive
```

Do not commit `.env` files, API keys, database passwords, or real user credentials.

### 6. Configure a read-only database user

The project includes `sql/readonly_role.sql` as an example for creating the `ldrajani_readonly` role and granting `SELECT` on the listed company tables.

Before executing it:

1. Replace `CHANGE_THIS_STRONG_PASSWORD` with a strong password.
2. Confirm the database name and approved table list match your setup.
3. Run it using a PostgreSQL administrator account.
4. Set `DATABASE_URL` to connect as the restricted read-only user, not as a database owner or superuser.

The application also includes SQL validation and a read-only database wrapper. These application-level controls are additional safeguards; PostgreSQL permissions should be the primary enforcement boundary.

### 7. Start the application

From the repository root:

```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8001
```

Or, from the `backend` directory:

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8001
```

Open:

- Login page: `http://127.0.0.1:8001/`
- Chat page: `http://127.0.0.1:8001/chatbot` (after login)
- Health check: `http://127.0.0.1:8001/health`
- API documentation: `http://127.0.0.1:8001/docs`

---

## API Reference

### Authentication

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| `POST` | `/api/auth/login` | Verify credentials and create session cookie | Public |
| `POST` | `/api/auth/logout` | Clear the browser session cookie and current in-memory history | Public route; clears cookie |
| `GET` | `/api/auth/me` | Return current authenticated user | Authenticated |

### Chat and utility

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| `GET` | `/` | Login page | Public |
| `GET` | `/login` | Login page | Public |
| `GET` | `/chatbot` | Chat interface | Authenticated |
| `POST` | `/api/chat` | Submit a question | Authenticated |
| `POST` | `/chat` | Chat endpoint alias | Authenticated |
| `POST` | `/api/chat/reset` | Clear current session's conversation history | Authenticated |
| `GET` | `/health` | Application and dependency status | Public |
| `GET` | `/docs` | FastAPI OpenAPI documentation | Public |

### Chat request

`POST /api/chat`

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

Example response shape:

```json
{
  "response": "Answer generated from the configured company database.",
  "answer": "Answer generated from the configured company database.",
  "mode": "sql"
}
```

The `mode` field indicates whether the request was handled as a general conversational message or as a company-data SQL request. Actual answer content depends on the configured database and question.

---

## Database Design

The included SQL script defines ten company-data tables:

| Table | Purpose |
|---|---|
| `departments` | Department names and locations |
| `designations` | Job titles and grades |
| `employees` | Employee identity, department, designation and employment status |
| `salaries` | Employee salary records and effective dates |
| `attendance` | Attendance dates and statuses |
| `leave_records` | Leave types, dates and approval status |
| `projects` | Project names, departments, status and budgets |
| `inventory` | Inventory items, quantities and values |
| `performance` | Employee performance ratings and remarks |
| `training_records` | Training programs and completion status |

The sample data is intended for local development and testing only. Replace it with properly governed company data only after access controls, privacy requirements, and database permissions have been reviewed.

---

## Tests

The repository includes five test modules:

| Test file | Coverage area |
|---|---|
| `tests/test_api.py` | API route behavior |
| `tests/test_auth.py` | Password hashing and session authentication |
| `tests/test_config.py` | Environment configuration |
| `tests/test_sql_agent.py` | Greeting detection, language routing and SQL-agent behavior |
| `tests/test_sql_safety.py` | SQL validation, table allowlisting and read-only execution |

Run the test suite from the repository root:

```bash
pytest -q
```

The presence of test files does not by itself establish that all tests pass in every environment. Run them after installing the dependencies and configuring the test environment.

---

## Current Limitations and Security Considerations

The following limitations are visible in the current source code and should be addressed before production use.

### 1. No role-based data authorization

The authenticated user record contains a `role`, but the chat endpoint currently checks authentication rather than applying different data permissions by role. A user with a valid session can reach the same chat functionality as other authenticated users. Implement server-side authorization rules before exposing salary, performance, attendance, or other restricted records.

### 2. User management is configuration-based

Users are loaded from environment configuration or a JSON file. There is no database-backed user-management interface, self-service account lifecycle, or complete administrative user-management workflow.

### 3. SQL validation is not a substitute for database permissions

The application validates SQL statements and wraps database execution with read-only safeguards. The validator is custom application code, not a full PostgreSQL SQL parser. Keep the database connection restricted to a dedicated read-only account, grant only approved `SELECT` permissions, and test adversarial SQL inputs. Do not connect with a database owner or superuser account.

### 4. Table allowlisting is optional

If `ALLOWED_TABLES` is unset or empty, configuration does not provide an explicit application-level table allowlist. Set it explicitly and keep it consistent with the tables granted to the read-only database role.

### 5. Session revocation is limited

Sessions are signed tokens with an expiry time. Logging out deletes the browser cookie and clears that session's in-memory chat history, but there is no persistent server-side session registry or token-revocation list. A copied token may remain valid until it expires or the signing secret changes.

### 6. Session secret must be configured

If `SESSION_SECRET` is not set, the application generates an ephemeral per-process secret. Sessions will become invalid after a process restart, and different worker processes may not share the same secret. Configure a strong, stable secret for deployment and manage it securely.

### 7. Secure cookie setting is disabled by default

`COOKIE_SECURE` defaults to `false` in the current configuration. Set `COOKIE_SECURE=true` when serving the application over HTTPS in production. The session cookie is configured as HttpOnly and SameSite=Lax.

### 8. CSRF protection needs review

Authentication uses cookies, but the current application does not implement a dedicated CSRF-token mechanism. Review and implement appropriate CSRF protection for state-changing requests before exposing the application to untrusted origins.

### 9. Conversation history is in memory

Conversation history is stored in the application process's memory. It is bounded, but it is lost on restart and is not shared between multiple worker processes or separate application instances.

### 10. Rate limiting is in memory

The sliding-window rate limiter is thread-safe within one process, but it is not shared across workers or multiple application instances. Use a shared store such as Redis if deploying multiple workers or instances.

### 11. SQL and LLM behavior require adversarial testing

Natural-language-to-SQL systems can misunderstand ambiguous requests, choose an unintended table, or produce incorrect interpretations of query results. Expand tests for prompt injection, unusual SQL syntax, sensitive columns, large result sets, and ambiguous follow-up questions. Always review the generated SQL and database permissions during security testing.

### 12. Synthetic sample data is small

The included seed script creates a small demonstration dataset. It is not sufficient to establish accuracy, scalability, or performance on a real company's full database.

### 13. Dependency versions are minimum-bounded, not fully locked

`requirements.txt` uses minimum version constraints rather than a complete lock file. Different installations may resolve different dependency versions. Add a tested lock or constraints file for repeatable deployments.

### 14. Frontend relies on external assets

The templates load frontend styling, fonts, and icons from external CDN services. The interface therefore depends on network access to those services. Consider self-hosting assets if offline operation or stricter content-security policies are required.

### 15. Production deployment hardening is incomplete

The repository does not provide a complete production deployment configuration, centralized session/rate-limit storage, monitoring stack, backup plan, or full operational security process. These should be designed before deployment with real company information.

---

## Recommended Future Improvements

- Implement role-based access control and column-level restrictions for sensitive company data.
- Add database-backed user management, account deactivation, and password reset workflows.
- Enforce a dedicated read-only PostgreSQL role and explicit table allowlist in every environment.
- Strengthen SQL validation and add adversarial SQL and prompt-injection tests.
- Add persistent session storage and server-side session revocation.
- Configure secure cookies, stable session secrets, HTTPS, and CSRF protection.
- Move rate limiting and conversation history to shared storage for multi-worker deployment.
- Add query auditing that records user identity, query mode, execution time, and relevant security events without unnecessarily logging sensitive data.
- Add larger synthetic datasets and broader evaluation questions for each supported language.
- Pin dependency versions and introduce repeatable development/production environments.
- Add deployment documentation, monitoring, backups, and operational runbooks.
- Consider self-hosting frontend assets and applying a restrictive Content Security Policy.

---

## Repository Hygiene

For source-code distribution, do not include local virtual environments, `.git` internals, Python cache directories, compiled `.pyc` files, `.env` files, or local secrets. Keep these excluded through `.gitignore`. Include only source files, SQL scripts, tests, templates, and documented configuration examples.

---

## License

No license file was present in the supplied project archive. Add a `LICENSE` file if you intend to distribute the project as open source. Without an explicit license, users do not receive a general open-source license to reuse or redistribute the code.

---

**Built with Python, FastAPI, LangChain, Groq, Llama 3.3, and PostgreSQL.**
