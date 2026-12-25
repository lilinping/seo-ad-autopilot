"""Keyword Research API endpoint."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/api/keywords", tags=["keywords"])


class KeywordResearchRequest(BaseModel):
    keyword: str | None = None
    keywords: list[str] | None = None
    seed: str | None = None
    url: str | None = None
    html: str | None = None
    target_market: str = "US"
    language: str = "en"
    cluster: bool = True


@router.post("/research")
async def research_keywords(request: KeywordResearchRequest) -> dict[str, Any]:
    """Run keyword research analysis."""
    import time

    from ..skills.base import SkillInput
    from ..skills.keyword_research import KeywordResearchSkill

    start = time.time()
    try:
        skill = KeywordResearchSkill()
        params: dict[str, Any] = {}
        if request.keyword:
            params["keyword"] = request.keyword
        if request.keywords:
            params["keywords"] = request.keywords
        if request.seed:
            params["seed"] = request.seed
        if request.url:
            params["url"] = request.url
        if request.html:
            params["html"] = request.html
        params["target_market"] = request.target_market
        params["language"] = request.language
        params["cluster"] = request.cluster

        output = skill.execute(SkillInput(params=params))
        elapsed = int((time.time() - start) * 1000)

        if output.success:
            return {
                "success": True,
                "data": output.result,
                "execution_time_ms": elapsed,
            }
        else:
            return {
                "success": False,
                "error": output.error,
                "execution_time_ms": elapsed,
            }
    except (
        RuntimeError,
        ValueError,
        TypeError,
        LookupError,
        AttributeError,
        OSError,
    ) as e:
        return {
            "success": False,
            "error": str(e),
            "execution_time_ms": int((time.time() - start) * 1000),
        }


@router.get("/data-source")
async def keyword_data_source_readiness() -> dict[str, Any]:
    """Report the real-data readiness of the keyword/search data source.

    Lets the console show a data-trust badge and an actionable remediation
    without having to run a full keyword research request first.
    """
    from ..data_provenance import evaluate_search_source_provenance

    provenance = evaluate_search_source_provenance()
    return {"success": True, "provenance": provenance.model_dump(by_alias=True)}
