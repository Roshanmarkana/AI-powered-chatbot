from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from sql_agent import ask_question


# ==========================
# PATH CONFIGURATION
# ==========================

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = BASE_DIR / "templates"


# ==========================
# FASTAPI APP
# ==========================

app = FastAPI()


templates = Jinja2Templates(
    directory=str(TEMPLATES_DIR)
)


# ==========================
# REQUEST MODEL
# ==========================

class ChatRequest(BaseModel):
    question: str
    language: str = "en"



# ==========================
# LOGIN PAGE
# ==========================

@app.get("/", response_class=HTMLResponse)
@app.get("/index.html", response_class=HTMLResponse)
@app.get("/login.html", response_class=HTMLResponse)
def login_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )



# ==========================
# CHATBOT PAGE
# ==========================

@app.get("/chatbot", response_class=HTMLResponse)
@app.get("/chatbot.html", response_class=HTMLResponse)
def chatbot_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="chatbot.html",
        context={}
    )



# ==========================
# CHAT API
# ==========================

@app.post("/chat")
@app.post("/api/chat")
def chat(request: ChatRequest):

    try:

        result = ask_question(request.question, request.language)


        if isinstance(result, dict):

            if "output" in result:
                return {
                    "response": result["output"],
                    "answer": result["output"]
                }


        return {
            "response": str(result),
            "answer": str(result)
        }


    except Exception as e:

        print("CHAT ERROR:", e)

        return {
            "response": "Error while processing request.",
            "answer": "Error while processing request."
        }



# ==========================
# SERVER START
# ==========================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8001,
        reload=True
    )