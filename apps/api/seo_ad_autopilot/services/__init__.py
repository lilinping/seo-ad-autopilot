"""Services package — GAP-007: service.py 拆分.

Original service.py (22577 lines) split into focused service modules:
    analysis_service.py     — site analysis orchestration
    content_service.py      — content generation & management
    ranking_service.py      — rank tracking
    competitor_service.py   — competitor analysis
    ad_service.py           — ad platform recommendations
    crawl_service.py        — crawl scheduling
    report_service.py       — report generation
    notification_service.py — alerts & notifications

WorkflowService (original core class) re-exported for backwards compatibility.
"""

from .ad_service import AdService
from .analysis_service import AnalysisService
from .competitor_service import CompetitorService
from .content_service import ContentService
from .crawl_service import CrawlService
from .notification_service import NotificationService
from .ranking_service import RankingService
from .report_service import ReportService

__all__ = [
    "AdService",
    "AnalysisService",
    "CompetitorService",
    "ContentService",
    "CrawlService",
    "NotificationService",
    "RankingService",
    "ReportService",
]
