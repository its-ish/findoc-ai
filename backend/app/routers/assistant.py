from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.assistant import AssistantUnavailable, explain, pick_tool
from app.services.assistant_tools import TOOLS

router = APIRouter(prefix="/assistant", tags=["assistant"])

NO_INFO = "I don't have information to answer that from the uploaded records."


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=300)


@router.get("/tools")
def list_tools():
    return list(TOOLS)


@router.get("/tools/{name}")
def run_tool(name: str, db: Session = Depends(get_db)):
    if name not in TOOLS:
        raise HTTPException(404, "Unknown tool.")
    return TOOLS[name](db)


@router.post("/ask")
def ask(body: Question, db: Session = Depends(get_db)):
    try:
        tool = pick_tool(body.question)
    except AssistantUnavailable as exc:
        raise HTTPException(503, str(exc))
    if tool is None:
        return {"question": body.question, "tool": None, "text": NO_INFO,
                "data": None, "evidence": []}

    result = TOOLS[tool](db)
    if result.get("answer") is None:
        return {"question": body.question, "tool": tool,
                "text": result.get("message", NO_INFO), "data": None, "evidence": []}

    try:
        text = explain(body.question, {"answer": result["answer"]})
    except AssistantUnavailable:
        text = None
    return {"question": body.question, "tool": tool, "text": text,
            "data": result["answer"], "evidence": result.get("evidence", [])}