from pydantic import BaseModel, Field

try:
    from .infrai_gateway import InfraiGateway
except ImportError:
    from infrai_gateway import InfraiGateway


class SuggestRequest(BaseModel):
    question: str = Field(min_length=3)
    matter_type: str = Field(min_length=2)
    deadline_days: int = Field(ge=0)


class Suggestion(BaseModel):
    question: str
    answer: str
    score: float


def choose_suggestion(request: SuggestRequest, candidates: list[dict], ranked: list[dict]) -> Suggestion | None:
    if not ranked:
        return None
    winner = ranked[0]
    score = float(winner.get("relevance_score", winner.get("score", 0)))
    if score < 0.55:
        return None
    index = int(winner.get("index", 0))
    record = candidates[index]
    return Suggestion(question=record["question"], answer=record["answer"], score=score)


def suggest(request: SuggestRequest, gateway: InfraiGateway) -> Suggestion | None:
    embedding = gateway.embed(request.question)
    candidates = gateway.query(embedding)
    texts = [item["metadata"]["question"] for item in candidates]
    ranked = gateway.rerank(request.question, texts)
    return choose_suggestion(request, candidates, ranked)
