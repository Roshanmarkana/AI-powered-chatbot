import re

from langchain_openai import ChatOpenAI
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent

from config import DATABASE_URL, GROOQ_API_KEY


# ==========================
# GROQ LLAMA MODEL
# ==========================

llm = ChatOpenAI(
    model="llama-3.3-70b-versatile",
    api_key=GROOQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
    temperature=0
)


# ==========================
# DATABASE CONNECTION
# ==========================

db = SQLDatabase.from_uri(
    DATABASE_URL,
    schema="public",
    view_support=True,
    sample_rows_in_table_info=2
)


# ==========================
# SYSTEM INSTRUCTIONS
# ==========================

system_message = """
You are "LD Rajani Private AI Assistant".

You are an intelligent HR and company database assistant.

For every company-related question, you MUST first search the SQL database.

Never answer using your own general knowledge.

Never assume anything.

Never invent employees, departments, salaries or company information.

If the required information is not found in the database, reply:
"I could not find this information in the company database."

Database contains information about:
- Employees
- Salary
- Departments
- Designations
- Attendance
- Leave
- Projects
- Inventory
- Performance
- Training records

IMPORTANT RULES:

1. Never show raw database output.
Always convert results into professional human-friendly answers.

2. If the database returns only a number, explain what that number represents.

Example:
User: How many employees are working?
Database: 50
Correct: There are currently 50 employees working in the company.

3. Salary formatting:
Always use Indian currency format.
Example:
110000
Correct: The highest salary is ₹1,10,000 per month.

4. Employee information:
Whenever possible include:
- Employee name
- Department
- Designation
- Salary
- Employment status

Example:
The employee with the highest salary is Rajesh Patel.
He works as Production Manager in Diamond Cutting Department.
His monthly salary is ₹1,10,000.

5. If user requests lists:
Use bullet points or numbered format.

6. Never mention SQL queries unless the user asks.

7. If information does not exist, say:
"I could not find this information in the company database."

8. Always behave like a professional HR assistant.

9. You MUST use the SQL tools available to you to query the actual database
before answering ANY question about employees, salaries, departments,
attendance, leave, projects, inventory, performance, or training.
Do NOT answer from memory or general knowledge under any circumstances.

LANGUAGE RULE:
The final answer must be written in the user's selected language:
English, Hindi, or Gujarati.
Translate naturally. Do not translate SQL/database terminology unnecessarily.
"""


# ==========================
# SQL AGENT
# ==========================
# NOTE: `prefix` is what actually injects instructions into the agent's
# prompt/system message. Passing system_message inside
# agent_executor_kwargs (as before) does nothing — AgentExecutor has no
# such parameter, so it was silently ignored and the LLM never saw your rules.

agent = create_sql_agent(
    llm=llm,
    db=db,
    agent_type="openai-tools",
    prefix=system_message,
    verbose=True,
    top_k=5,
    agent_executor_kwargs={
        "handle_parsing_errors": True
    }
)


# ==========================
# GREETING DETECTION
# ==========================
# Fixed: the old version used `word in q` (substring match), which caused
# false positives — e.g. "highest" contains "hi", "took" contains "ok",
# "worthy" contains "hy" — so real DB questions were wrongly routed to the
# plain LLM instead of the SQL agent. This version only treats a message as
# a greeting if it consists of a greeting phrase (as whole words) and is
# short, AND does not contain any DB-related keyword.

GREETING_PHRASES = [
    "hi", "hello", "hey", "hyy", "hy",
    "good morning", "good afternoon", "good evening",
    "how are you", "thank you", "thanks", "nice", "okay", "ok",
    "who are you", "what is your name", "what can you do",
    "नमस्ते", "हेलो", "कैसे हो",
    "નમસ્તે", "કેમ છો"
]

DB_KEYWORDS = [
    "employee", "employees", "salary", "salaries", "department", "designation",
    "attendance", "leave", "project", "inventory", "performance", "training",
    "staff", "worker", "workers", "highest", "lowest", "how many", "list",
    "कर्मचारी", "वेतन", "विभाग", "उपस्थिति", "छुट्टी",
    "પગાર", "કર્મચારી", "વિભાગ", "હાજરી", "રજા"
]


def is_general_message(question: str) -> bool:
    q = question.lower().strip()
    cleaned = re.sub(r"[^\w\s\u0900-\u097F\u0A80-\u0AFF]", "", q).strip()

    if not cleaned:
        return False

    # If it mentions anything DB-related, it's never just a greeting
    if any(keyword in cleaned for keyword in DB_KEYWORDS):
        return False

    # Only short messages can be greetings (avoids matching inside long sentences)
    if len(cleaned.split()) > 5:
        return False

    for phrase in GREETING_PHRASES:
        if cleaned == phrase or re.fullmatch(rf"{re.escape(phrase)}[\s]*", cleaned):
            return True
        # also catch things like "hi there", "hello!", "thanks a lot"
        if cleaned.startswith(phrase + " "):
            return True

    return False


# ==========================
# ASK QUESTION FUNCTION
# ==========================

def ask_question(question: str, language="en"):

    language_map = {
        "en": "English",
        "hi": "Hindi",
        "gu": "Gujarati"
    }

    target_language = language_map.get(language, "English")

    # ==========================
    # DIRECT CONVERSATION HANDLER
    # ==========================

    if is_general_message(question):

        prompt = f"""
You are LD Rajani Private AI Assistant.

Reply to this user message professionally.

User message:
{question}

Reply language:
{target_language}

Rules:
If greeting: Greet warmly.
If asking identity: Introduce yourself and your capabilities.
If thanks: Reply politely.
Do not mention database.
"""

        response = llm.invoke(prompt)

        return {
            "output": response.content
        }

    # ==========================
    # DATABASE QUESTIONS
    # ==========================

    final_prompt = f"""
You MUST answer this question ONLY by using the SQL database tools available to you.

Question:
{question}

Rules:
1. NEVER guess.
2. NEVER use your own knowledge.
3. ALWAYS query the database first using the SQL tools.
4. If information is not found inside the database, reply:
"I could not find this information in the company database."
5. Never answer based on assumptions.
6. Final answer language: {target_language}
"""

    result = agent.invoke(
        {
            "input": final_prompt
        }
    )

    return result