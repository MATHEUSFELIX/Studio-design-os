import random
from app.agents.base import BaseAgent, ScoreResult


class BrandGuardianAgent(BaseAgent):
    """Validates brand DNA adherence + guideline compliance.

    Mock: rule-based checks on attributes.
    Real: cosine similarity vs brand custom style embedding + rules engine.
    """
    name = "brand_guardian"

    async def evaluate(self, design_data: dict) -> ScoreResult:
        attrs = design_data.get("attributes", {})
        brand_data = design_data.get("brand", {})

        # Mock brand fit based on positioning alignment
        positioning = brand_data.get("positioning", "mid-market")
        preco_min = attrs.get("faixa_preco_min", 100)
        preco_max = attrs.get("faixa_preco_max", 300)
        avg_price = (preco_min + preco_max) / 2 if preco_min and preco_max else 200

        # Price alignment
        price_ranges = {
            "luxury": (500, 2000), "premium": (200, 800),
            "mid-market": (80, 300), "fast-fashion": (20, 100),
        }
        low, high = price_ranges.get(positioning, (80, 300))
        price_fit = 1.0 if low <= avg_price <= high else max(0, 1 - abs(avg_price - (low + high) / 2) / 500)

        style_similarity = random.uniform(0.6, 0.95)
        color_compliance = random.uniform(0.7, 1.0)
        positioning_fit = min(1.0, price_fit + random.uniform(-0.1, 0.1))

        brand_fit_score = (
            0.40 * style_similarity +
            0.30 * color_compliance +
            0.20 * positioning_fit +
            0.10 * random.uniform(0.7, 1.0)  # rules compliance
        ) * 100

        compliance_flags = []
        if price_fit < 0.5:
            compliance_flags.append("Price point outside brand range")
        if style_similarity < 0.6:
            compliance_flags.append("Visual style diverges from brand DNA")

        return ScoreResult(
            score=round(brand_fit_score, 2),
            breakdown={
                "style_similarity": round(style_similarity * 100, 1),
                "color_compliance": round(color_compliance * 100, 1),
                "positioning_fit": round(positioning_fit * 100, 1),
                "compliance_flags": compliance_flags,
            },
            confidence=0.90,
        )
