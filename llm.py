"""The LLM does two jobs only: (1) pull fields out of the user's words, (2) explain Python's result."""
import json
import os
import re

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from .lookups import list_items

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


class LLMNotReady(Exception):
    pass


class RequestFields(BaseModel):
    employee_id: str = Field("", description="Employee ID exactly as typed, else empty")
    item: str = Field("", description="Item or access requested, else empty")
    justification: str = Field("", description="Business reason in the user's words, else empty")
    duration_months: str = Field("", description="Number of months, else empty")


def get_llm():
    if not os.getenv("GROQ_API_KEY"):
        raise LLMNotReady("Chat needs the GROQ_API_KEY environment variable. See README.md. "
                          "The Form option works without it.")
    from langchain_groq import ChatGroq
    return ChatGroq(model=MODEL, temperature=0)


def extract_fields(llm, message, known):
    """Return only the fields the user actually gave."""
    system = ("Extract IT service request fields from the user's message. Never guess; leave unknown fields empty. "
              f"If the item clearly matches one of these, use that exact name: {', '.join(list_items())}. "
              f"Fields already known: {json.dumps(known)}. The message may be a short answer to a missing field.")
    found = llm.with_structured_output(RequestFields, method="function_calling").invoke(
        [SystemMessage(content=system), HumanMessage(content=message)])
    fields = {k: str(v).strip() for k, v in found.model_dump().items() if str(v).strip()}
    # Guard against invented values: IDs and numbers must be in what the user typed.
    if fields.get("employee_id", "").casefold() not in message.casefold():
        fields.pop("employee_id", None)
    months = fields.get("duration_months")
    if months and months not in re.findall(r"\d+", message) and "year" not in message.lower():
        fields.pop("duration_months")
    words = re.findall(r"[a-z]{4,}", fields.get("justification", "").lower())
    if words and sum(w in message.lower() for w in words) < len(words) / 2:
        fields.pop("justification")
    return fields


def explain(llm, result):
    system = ("Explain this IT request result in 3 to 5 short, simple sentences. Use ONLY the JSON given. "
              "Do not change the outcome, add rules or sources, or say anything is approved or granted.")
    return llm.invoke([SystemMessage(content=system), HumanMessage(content=json.dumps(result))]).content
