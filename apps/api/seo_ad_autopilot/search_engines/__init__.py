"""Search engines package — unified export for all adapters.

Phase 1 P1 (SE-001): all adapters exported from this package.

Standard interface each adapter exposes:
    adapter.search(query, num_results=10, locale="en", **kwargs)
    -> list[SearchResult]

SearchResult fields: title, url, snippet, position, [feature], [source]
"""

from .baidu import BaiduSearchEngine
from .base import (
    SearchEngine,
    SearchFeature,
    SearchProvider,
    SearchResult,
)
from .bing import BingSearchEngine
from .chatgpt import ChatGPTGEOEngine as ChatGPTSearchEngine
from .chinese_ai import DeepSeekGEOEngine as ChineseAISearchEngine
from .claude import ClaudeGEOEngine as ClaudeSearchEngine
from .google import GoogleSearchEngine
from .latest import DuckDuckGoSearchEngine as LatestSearchEngine
from .perplexity import PerplexityGEOEngine as PerplexitySearchEngine
from .qihoo360 import Qihoo360SearchEngine
from .sogou import SogouSearchEngine
from .yandex import YandexSearchEngine

__all__ = [
    "BaiduSearchEngine",
    "BingSearchEngine",
    # AI-powered search engines
    "ChatGPTSearchEngine",
    "ChineseAISearchEngine",
    "ClaudeSearchEngine",
    # Traditional search engines
    "GoogleSearchEngine",
    # Latest / experimental
    "LatestSearchEngine",
    "PerplexitySearchEngine",
    # Chinese traditional engines
    "Qihoo360SearchEngine",
    # Base classes / models
    "SearchEngine",
    "SearchFeature",
    "SearchProvider",
    "SearchResult",
    "SogouSearchEngine",
    "YandexSearchEngine",
]

# Convenience lookup: engine_name (lower) → class
ENGINE_REGISTRY: dict[str, type] = {
    "google": GoogleSearchEngine,
    "bing": BingSearchEngine,
    "baidu": BaiduSearchEngine,
    "yandex": YandexSearchEngine,
    "chatgpt": ChatGPTSearchEngine,
    "claude": ClaudeSearchEngine,
    "perplexity": PerplexitySearchEngine,
    "chinese_ai": ChineseAISearchEngine,
    "qihoo360": Qihoo360SearchEngine,
    "sogou": SogouSearchEngine,
    "latest": LatestSearchEngine,
}


def get_engine(name: str) -> "SearchEngine":
    """Instantiate a search engine adapter by name (case-insensitive)."""
    cls = ENGINE_REGISTRY.get(name.lower())
    if cls is None:
        available = list(ENGINE_REGISTRY)
        raise ValueError(
            f"Unknown search engine {name!r}. Available engines: {available}"
        )
    return cls()
