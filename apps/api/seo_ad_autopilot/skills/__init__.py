"""Skills execution layer for SEO_AD_BOT.

All skill classes are exported here. See Architecture §5.2-5.4 for skill taxonomy.
"""

from .ad_slot_auditor import AdSlotAuditorSkill
from .aio_optimizer import (
    AIOCitationTrackerSkill,
    EEATEnhancerSkill,
    LLMTxtGeneratorSkill,
)
from .amazon_ads_report import AmazonAdsReportSkill
from .analyze import SiteAnalyzerSkill, StyleExtractorSkill
from .base import Skill, SkillCategory, SkillInput, SkillOutput
from .competitor_analysis import CompetitorKeywordGapSkill, ContentGapAnalysisSkill
from .content_decay import ContentDecayDetectorSkill
from .crawl import SiteCrawlerSkill
from .crux_rum import CrUXCollectorSkill, RUMSnippetInjectorSkill
from .deploy import CMSPublisherSkill, GitHubPRCreatorSkill
from .ecommerce_analysis import EcommerceAnalysisSkill
from .extra import (
    AdTelemetryBinderSkill,
    AdWrapperRendererSkill,
    ContentModulePublisherSkill,
    InternalLinkBuilderSkill,
    PerfProbeBinderSkill,
    SitemapUpdaterSkill,
)
from .generate import ContentGeneratorSkill, SchemaBuilderSkill
from .header_bidding import (
    AdRefreshStrategySkill,
    FloorPriceOptimizerSkill,
    HeaderBiddingConfigGeneratorSkill,
)
from .keyword_research import KeywordResearchSkill
from .monitor import AlertManagerSkill, MetricsCollectorSkill
from .rank_tracking import RankSnapshotSkill, SERPFeatureTrackerSkill
from .real_data import (
    AhrefsKeywordExplorerSkill,
    AhrefsSiteExplorerSkill,
    AmazonAdsNodeReporterSkill,
    AmazonAdsReporterSkill,
    DataForKeywordResearchSkill,
)
from .registry import SkillRegistry
from .rollback_executor import RollbackExecutorSkill
from .web_scraper import RSSFeedSkill, WebScraperSkill, YouTubeTranscriptSkill

__all__ = [
    "AIOCitationTrackerSkill",
    "AdRefreshStrategySkill",
    # Ad slot auditor (PRD §5.2)
    "AdSlotAuditorSkill",
    "AdTelemetryBinderSkill",
    "AdWrapperRendererSkill",
    "AhrefsKeywordExplorerSkill",
    "AhrefsSiteExplorerSkill",
    "AlertManagerSkill",
    "AmazonAdsNodeReporterSkill",
    # Ads
    "AmazonAdsReportSkill",
    "AmazonAdsReporterSkill",
    "CMSPublisherSkill",
    # Competitor analysis
    "CompetitorKeywordGapSkill",
    # Content decay
    "ContentDecayDetectorSkill",
    "ContentGapAnalysisSkill",
    # Generate
    "ContentGeneratorSkill",
    "ContentModulePublisherSkill",
    # CrUX / RUM
    "CrUXCollectorSkill",
    # Real data
    "DataForKeywordResearchSkill",
    "EEATEnhancerSkill",
    "EcommerceAnalysisSkill",
    "FloorPriceOptimizerSkill",
    # Deploy
    "GitHubPRCreatorSkill",
    # Header bidding
    "HeaderBiddingConfigGeneratorSkill",
    # SEO/AD extra skills (PRD §4.5, §5.2, Architecture §5.2-5.3)
    "InternalLinkBuilderSkill",
    # Keywords
    "KeywordResearchSkill",
    # AIO optimizer
    "LLMTxtGeneratorSkill",
    # Monitor
    "MetricsCollectorSkill",
    "PerfProbeBinderSkill",
    "RSSFeedSkill",
    "RUMSnippetInjectorSkill",
    # Rank tracking
    "RankSnapshotSkill",
    # Rollback executor (Architecture §5.4)
    "RollbackExecutorSkill",
    "SERPFeatureTrackerSkill",
    "SchemaBuilderSkill",
    "SiteAnalyzerSkill",
    # Crawl
    "SiteCrawlerSkill",
    "SitemapUpdaterSkill",
    # Base
    "Skill",
    "SkillCategory",
    "SkillInput",
    "SkillOutput",
    "SkillRegistry",
    # Analyze
    "StyleExtractorSkill",
    # Web scraper
    "WebScraperSkill",
    "YouTubeTranscriptSkill",
]
