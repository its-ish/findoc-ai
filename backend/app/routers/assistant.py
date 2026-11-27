from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.assistant_tools import TOOLS

router = APIRouter(prefix="/assistant", tags=["assistant"])


@router.get("/tools")
def list_tools():
    return list(TOOLS)


@router.get("/tools/{name}")
def run_tool(name: str, db: Session = Depends(get_db)):
    if name not in TOOLS:
        raise HTTPException(404, "Unknown tool.")
    return TOOLS[name](db)