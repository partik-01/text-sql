from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from executor import AgentRunner

app = FastAPI(title="Mini Text-to-SQL Agent", version="1.0.0")
agent = AgentRunner()


class QuestionRequest(BaseModel):
    question: str = Field(..., min_length=1, description="Natural language question")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/agent/sql")
def agent_sql(payload: QuestionRequest) -> dict:
    execution = agent.answer(payload.question, max_retries=3)
    return execution.to_api_dict()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
