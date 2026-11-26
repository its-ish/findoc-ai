from fastapi import FastAPI

app = FastAPI(
    title="FinDoc AI",
    description="Intelligent financial document processing and reconciliation",
    version="0.1.0",
)
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="FinDoc AI",
    description="Intelligent financial document processing and reconciliation",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "Welcome to FinDoc AI"}


@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/about")
def about():
    return {
        "project": "FinDoc AI",
        "version": "0.1.0"
    }