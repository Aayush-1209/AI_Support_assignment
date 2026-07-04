import json
import os

from fastapi import FastAPI
from dotenv import load_dotenv
import google.generativeai as genai
from tools import create_ticket, get_customer, get_ticket

from models import AskRequest
from prompts import SYSTEM_PROMPT

from rag import retrieve_context
from prompts import RAG_PROMPT

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")

app = FastAPI()


@app.post("/ask")
def ask(req: AskRequest):

    # -------- RAG CHECK --------
    question = req.question.lower()

    policy_keywords = [
        "policy",
        "leave",
        "vacation",
        "work from home",
        "wfh",
        "password",
        "it policy",
        "support policy",
    ]

    if any(keyword in question for keyword in policy_keywords):

        context = retrieve_context(req.question)

        rag_prompt = RAG_PROMPT.format(
            context=context,
            question=req.question
        )

        try:
            response = model.generate_content(rag_prompt)

            return {
                "success": True,
                "action": "rag",
                "answer": response.text
            }

        except Exception as e:
            return {
                "success": False,
                "answer": "Unable to retrieve company information.",
                "error": str(e)
            }
    prompt = f"""
{SYSTEM_PROMPT}

User Question:
{req.question}
"""

    try:
        response = model.generate_content(prompt)
    except Exception as e:
        return {
        "success": False,
        "answer": "AI service unavailable.",
        "error": str(e)
    }

    text = response.text.strip()

    if text.startswith("```json"):
        text = text.replace("```json", "").replace("```", "").strip()
    elif text.startswith("```"):
        text = text.replace("```", "").strip()

    try:
        data = json.loads(text)

        action = data.get("action")

        if action == "create_ticket":

            ticket = create_ticket(data["issue"])

            return {
                "answer": "Ticket created successfully.",
                "ticket": ticket
            }

        elif action == "get_customer":

            customer = get_customer(data["name"])

            if customer:
                return customer

            return {
                "answer": "Customer not found."
            }

    except Exception:
        return {
            "answer": text
        }