"""AdSlotAuditor Skill - Scan DOM for ad placement candidates with exclusion zones.

Implements PRD §5.2 requirements:
- Scan DOM for visual attention zones, content breakpoints, scroll-return zones
- Exclude conversion-critical areas (CTA, checkout, forms, price, payment)
- Score each candidate: visibility, UX impact, conversion risk, ad type fit
- Output selector-level candidate list with priority ranking
- Explicitly recommend "no ads" when all candidates score below threshold
"""

from __future__ import annotations

import time
from typing import Any

if __package__:
    from .base import Skill, SkillCategory, SkillInput, SkillOutput, SkillRiskLevel
else:
    # Allow a local review without importing the API and initializing its database.
    from base import Skill, SkillCategory, SkillInput, SkillOutput, SkillRiskLevel

# ── Default exclusion zones (PRD §5.2) ──────────────────────────────────────

DEFAULT_EXCLUSION_ZONES: list[dict[str, Any]] = [
    {
        "selector": ".buy-button, .add-to-cart, .checkout-cta, [data-cta='buy']",
        "reason": "Primary purchase CTA",
        "priority": "critical",
    },
    {
        "selector": ".checkout, .payment-form, .billing-form",
        "reason": "Checkout / payment flow",
        "priority": "critical",
    },
    {
        "selector": ".price, .pricing, .discount-code",
        "reason": "Price display area",
        "priority": "high",
    },
    {
        "selector": "header nav, .main-nav, .site-header",
        "reason": "Primary navigation",
        "priority": "high",
    },
    {
        "selector": ".lead-form, .contact-form, .signup-form",
        "reason": "Lead generation form",
        "priority": "high",
    },
    {
        "selector": "footer .legal, footer .privacy",
        "reason": "Legal / privacy links",
        "priority": "medium",
    },
]


class AdSlotAuditorSkill(Skill):
    """AdSlotAuditor — scan DOM and score ad placement candidates.

    Risk level: read_only (analysis only, no modification).
    """

    @property
    def name(self) -> str:
        return "AdSlotAuditor"

    @property
    def description(self) -> str:
        return (
            "Scan DOM structure to identify safe ad placement candidates. "
            "Excludes conversion-critical zones. Scores each candidate on "
            "visibility, UX impact, conversion risk, and ad-type fit. "
            "Outputs ranked selector-level candidates or explicit no-ad recommendation."
        )

    @property
    def category(self) -> SkillCategory:
        return SkillCategory.ANALYZE

    @property
    def risk_level(self) -> SkillRiskLevel:
        return SkillRiskLevel.READ_ONLY

    @property
    def requires_approval(self) -> bool:
        return False

    @property
    def rollback_supported(self) -> bool:
        return True  # Analysis-only, but supports "undo" via removing candidates

    def execute(self, skill_input: SkillInput) -> SkillOutput:
        start = time.time()

        url = skill_input.url or skill_input.params.get("url", "")
        dom_snapshot = skill_input.params.get(
            "dom_snapshot", skill_input.context.get("dom_snapshot")
        )
        strategy = skill_input.params.get("strategy", "conservative")
        custom_exclusions = skill_input.params.get("exclude_selectors", [])
        page_type = skill_input.params.get("page_type", "unknown")
        site_business = skill_input.params.get("site_business", "unknown")

        elements = (
            dom_snapshot.get("elements") if isinstance(dom_snapshot, dict) else None
        )
        if not isinstance(elements, list) or not elements:
            return self._create_output(
                success=False,
                error="Supply a nonempty dom_snapshot.elements list. A URL alone is not fetched.",
                execution_time_ms=int((time.time() - start) * 1000),
            )

        try:
            # Merge default + custom exclusion zones
            exclusion_zones = self._build_exclusion_zones(custom_exclusions)

            # Scan for candidates
            candidates, excluded = self._scan_candidates(elements, exclusion_zones)

            # Score each candidate
            scored_candidates = []
            for c in candidates:
                scored = self._score_candidate(c, page_type, site_business, strategy)
                scored_candidates.append(scored)

            # Sort by composite score descending
            scored_candidates.sort(key=lambda x: x["composite_score"], reverse=True)

            # Apply strategy filter
            min_score = self._strategy_min_score(strategy)
            viable = [c for c in scored_candidates if c["composite_score"] >= min_score]

            # Determine ad fit level (A/B/C/D)
            ad_fit = self._compute_ad_fit_level(viable, page_type, site_business)

            # Build recommendation
            if not viable:
                if not scored_candidates:
                    ad_fit["reason"] = (
                        "No eligible block remained in the supplied snapshot."
                    )
                recommendation = {
                    "action": "no_ads",
                    "reason": (
                        f"No candidate reached the threshold ({min_score})."
                        if scored_candidates
                        else ad_fit["reason"]
                    ),
                    "ad_fit_level": ad_fit["level"],
                }
            else:
                recommendation = {
                    "action": "proceed",
                    "top_candidates": viable[:5],
                    "ad_fit_level": ad_fit["level"],
                    "ad_fit_reason": ad_fit["reason"],
                    "suggested_ad_types": ad_fit["suggested_ad_types"],
                }

            execution_ms = int((time.time() - start) * 1000)

            return self._create_output(
                success=True,
                result={
                    "url": url,
                    "strategy": strategy,
                    "page_type": page_type,
                    "exclusion_zones_count": len(exclusion_zones),
                    "excluded": excluded,
                    "total_candidates": len(scored_candidates),
                    "viable_candidates": len(viable),
                    "candidates": scored_candidates[:20],
                    "ad_fit": ad_fit,
                    "recommendation": recommendation,
                },
                execution_time_ms=execution_ms,
            )

        except (
            AttributeError,
            LookupError,
            TypeError,
            ValueError,
            ArithmeticError,
        ) as e:
            return self._create_output(
                success=False,
                error=f"AdSlotAuditor failed: {e!s}",
                execution_time_ms=int((time.time() - start) * 1000),
            )

    def get_input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Optional label, never fetched",
                },
                "dom_snapshot": {
                    "type": "object",
                    "required": ["elements"],
                    "properties": {
                        "elements": {
                            "type": "array",
                            "minItems": 1,
                            "items": {
                                "type": "object",
                                "required": ["tag", "selector"],
                                "properties": {
                                    "tag": {"type": "string", "minLength": 1},
                                    "selector": {"type": "string", "minLength": 1},
                                },
                            },
                        }
                    },
                },
                "strategy": {
                    "type": "string",
                    "enum": ["aggressive", "moderate", "conservative"],
                    "default": "conservative",
                },
                "exclude_selectors": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Additional CSS selectors to exclude",
                },
                "page_type": {
                    "type": "string",
                    "description": "home|category|product|content|faq",
                },
                "site_business": {
                    "type": "string",
                    "description": "ecommerce|content|saas|tool|local",
                },
            },
            "required": ["dom_snapshot"],
        }

    def get_output_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "candidates": {"type": "array"},
                "excluded": {"type": "array"},
                "ad_fit": {"type": "object"},
                "recommendation": {"type": "object"},
                "viable_candidates": {"type": "integer"},
            },
        }

    # ── Private helpers ──────────────────────────────────────────────────────

    def _build_exclusion_zones(self, custom: list[str]) -> list[dict[str, Any]]:
        if not isinstance(custom, list) or any(
            not isinstance(item, str) or not item.strip() for item in custom
        ):
            raise ValueError("exclude_selectors must be a list of nonempty strings")
        zones = list(DEFAULT_EXCLUSION_ZONES)
        for sel in custom:
            zones.append(
                {
                    "selector": sel,
                    "reason": "User-specified exclusion",
                    "priority": "high",
                }
            )
        return zones

    def _scan_candidates(
        self,
        elements: list[dict[str, Any]],
        exclusions: list[dict[str, Any]],
    ) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
        candidates = []
        excluded = []
        for index, elem in enumerate(elements):
            if not isinstance(elem, dict) or any(
                not isinstance(elem.get(key), str) or not elem[key].strip()
                for key in ("tag", "selector")
            ):
                raise ValueError(f"Element {index} needs a tag and a nonempty selector")
            selector = elem["selector"].strip()
            tag = elem["tag"].strip().lower()
            reason = self._exclusion_reason(selector, exclusions)
            if reason:
                excluded.append({"selector": selector, "reason": reason})
                continue

            if tag in ("div", "section", "article", "aside", "main"):
                candidates.append(
                    {
                        "selector": selector,
                        "tag": tag,
                        "position_type": self._infer_position_type(selector, elem),
                        "base_visibility": self._estimate_visibility(elem),
                        "base_ux_impact": self._estimate_ux_impact(elem),
                        "description": elem.get("class", selector),
                    }
                )

        return candidates, excluded

    def _exclusion_reason(
        self, selector: str, exclusions: list[dict[str, Any]]
    ) -> str | None:
        sel_lower = selector.lower()
        for zone in exclusions:
            for part in zone["selector"].lower().split(","):
                if part.strip() and part.strip() in sel_lower:
                    return zone["reason"]
        return None

    def _infer_position_type(self, selector: str, elem: dict[str, Any]) -> str:
        sel = selector.lower()
        if "sidebar" in sel or "aside" in sel:
            return "sidebar"
        if "footer" in sel or "after" in sel:
            return "after_content"
        if "feed" in sel or "card" in sel or "grid" in sel:
            return "in_feed"
        if "related" in sel or "recommend" in sel:
            return "related"
        return "in_article"

    def _estimate_visibility(self, elem: dict[str, Any]) -> float:
        """Estimate visibility score 0-1 based on element properties."""
        base = 0.5
        # Larger elements are more visible
        area = elem.get("area", 0)
        if area > 50000:
            base += 0.2
        elif area > 20000:
            base += 0.1
        # Above-fold bonus
        if elem.get("above_fold", False):
            base += 0.15
        return min(1.0, base)

    def _estimate_ux_impact(self, elem: dict[str, Any]) -> float:
        """Estimate UX disruption score 0-1 (lower is better)."""
        base = 0.3
        # Dense content areas are more disruptive
        if elem.get("text_density", 0) > 0.7:
            base += 0.2
        # Interactive elements nearby increase disruption
        if elem.get("has_interactive", False):
            base += 0.15
        return min(1.0, base)

    def _score_candidate(
        self,
        candidate: dict[str, Any],
        page_type: str,
        site_business: str,
        strategy: str,
    ) -> dict[str, Any]:
        """Score a single ad placement candidate (PRD §5.2 four dimensions)."""
        visibility = candidate.get("base_visibility", 0.5)
        ux_impact = candidate.get("base_ux_impact", 0.3)

        # Conversion risk: higher on product/checkout pages
        conversion_risk = self._conversion_risk(candidate, page_type, site_business)

        # Ad type fit: which ad formats work here
        ad_type_fit = self._ad_type_fit(candidate, page_type)

        # Composite score: weighted average (higher = better candidate)
        # Visibility high, UX impact low, conversion risk low
        composite = (
            visibility * 0.35
            + (1.0 - ux_impact) * 0.30
            + (1.0 - conversion_risk) * 0.25
            + ad_type_fit["score"] * 0.10
        )

        return {
            **candidate,
            "visibility_score": round(visibility, 3),
            "ux_impact_score": round(ux_impact, 3),
            "conversion_risk_score": round(conversion_risk, 3),
            "ad_type_fit": ad_type_fit,
            "composite_score": round(composite, 3),
        }

    def _conversion_risk(
        self, candidate: dict[str, Any], page_type: str, site_business: str
    ) -> float:
        """Assess conversion path interference risk 0-1."""
        risk = 0.2  # base

        # Product pages have higher conversion risk
        if page_type in ("product", "checkout"):
            risk += 0.3
        elif page_type == "category":
            risk += 0.15

        # Ecommerce sites: conversion is sacred
        if site_business == "ecommerce":
            risk += 0.15

        # Sidebar/related positions are lower risk
        pos = candidate.get("position_type", "")
        if pos in ("sidebar", "related"):
            risk -= 0.1
        elif pos == "in_feed":
            risk += 0.1

        return max(0.0, min(1.0, risk))

    def _ad_type_fit(self, candidate: dict[str, Any], page_type: str) -> dict[str, Any]:
        """Determine which ad types fit this position."""
        pos = candidate.get("position_type", "")
        types = []
        score = 0.5

        if pos == "in_article":
            types = ["in_article", "native", "text"]
            score = 0.7
        elif pos == "sidebar":
            types = ["display", "native", "recommendation"]
            score = 0.6
        elif pos == "after_content":
            types = ["native", "recommendation", "display"]
            score = 0.75
        elif pos == "in_feed":
            types = ["in_feed", "native"]
            score = 0.65
        elif pos == "related":
            types = ["recommendation", "native"]
            score = 0.55
        else:
            types = ["native"]
            score = 0.4

        return {"types": types, "score": score}

    def _strategy_min_score(self, strategy: str) -> float:
        thresholds = {
            "aggressive": 0.35,
            "moderate": 0.50,
            "conservative": 0.60,
        }
        return thresholds.get(strategy, 0.60)

    def _compute_ad_fit_level(
        self,
        viable: list[dict[str, Any]],
        page_type: str,
        site_business: str,
    ) -> dict[str, Any]:
        """Compute A/B/C/D ad fit level per PRD §5.1."""
        if not viable:
            return {
                "level": "D",
                "reason": "No candidate reached the strategy threshold.",
                "suggested_ad_types": [],
            }

        avg_composite = sum(c["composite_score"] for c in viable) / len(viable)
        avg_conversion_risk = sum(c["conversion_risk_score"] for c in viable) / len(
            viable
        )

        # Level A: content/news pages, high dwell, CTA separable
        if (
            page_type in ("content", "blog", "article")
            and avg_composite >= 0.65
            and avg_conversion_risk < 0.4
        ):
            return {
                "level": "A",
                "reason": "Content page with high placement scores and low estimated conversion risk.",
                "suggested_ad_types": ["native", "in_feed", "in_article"],
            }

        # Level B: ecommerce pages, light native only
        if (
            site_business == "ecommerce"
            and avg_composite >= 0.55
            and avg_conversion_risk < 0.55
        ):
            return {
                "level": "B",
                "reason": "Ecommerce page. Only non-interruptive native or brand-sponsored slots recommended.",
                "suggested_ad_types": ["native", "sponsored"],
            }

        # Level C: high-conversion pages, sponsored only
        if page_type in ("product", "checkout") or avg_conversion_risk >= 0.55:
            return {
                "level": "C",
                "reason": "High-conversion page with short conversion path. Only sponsored slots or no ads.",
                "suggested_ad_types": ["sponsored"],
            }

        # Level D: insufficient content or layout
        if avg_composite < 0.45:
            return {
                "level": "D",
                "reason": "Page content too thin or layout too constrained. Prioritize content expansion before ads.",
                "suggested_ad_types": [],
            }

        # Default: moderate B
        return {
            "level": "B",
            "reason": "Moderate ad suitability. Proceed with caution and A/B testing.",
            "suggested_ad_types": ["native", "display"],
        }


def main() -> None:
    """Review named snapshots without starting a server or using a provider."""
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Review local ad placements offline")
    parser.add_argument(
        "snapshots", type=Path, help="JSON mapping page names to skill parameters"
    )
    args = parser.parse_args()
    try:
        pages = json.loads(args.snapshots.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if not isinstance(pages, dict) or not pages:
        parser.error("Expected a nonempty object of named snapshots")

    auditor = AdSlotAuditorSkill()
    report = []
    for name, params in pages.items():
        if not isinstance(params, dict):
            parser.error(f"{name} needs an object containing dom_snapshot")
        output = auditor.execute(SkillInput(params=params))
        if not output.success:
            parser.error(f"{name} — {output.error}")
        result = output.result
        decision = result["recommendation"]
        report.append(f"{name}  {decision['action']}")
        for slot in decision.get("top_candidates", []):
            report.append(
                f"  review   {slot['selector']}  {slot['composite_score']:.3f}"
            )
        for item in result["excluded"]:
            report.append(f"  exclude  {item['selector']}  {item['reason']}")
        if decision["action"] == "no_ads":
            report.append(f"  {decision['reason']}")
    print("\n".join(report))


if __name__ == "__main__":
    main()
