import random
from app.agents.base import BaseAgent, ScoreResult


class CommercialAnalysisAgent(BaseAgent):
    """Estimates demand + market fit + trend alignment.

    Mock: rule-based scoring from attributes.
    Real: LightGBM model trained on historical sell-through.
    """
    name = "commercial_analysis"

    CATEGORY_BASELINE = {
        "dresses": 72, "tops": 65, "bottoms": 60,
        "outerwear": 68, "accessories": 55,
    }

    SEASON_MULTIPLIER = {
        "spring/summer": 1.1, "fall/winter": 1.05, "all-year": 1.0,
    }

    async def evaluate(self, design_data: dict) -> ScoreResult:
        attrs = design_data.get("attributes", {})
        categoria = attrs.get("categoria", "tops")
        sazonalidade = attrs.get("sazonalidade", "all-year")
        ocasiao = attrs.get("ocasiao", [])

        base = self.CATEGORY_BASELINE.get(categoria, 60)
        season_mult = self.SEASON_MULTIPLIER.get(sazonalidade, 1.0)

        trend_signal = random.uniform(0.5, 0.9)
        occasion_bonus = 5 if "formal" in ocasiao or "evening" in ocasiao else 0

        commercial_score = base * season_mult + trend_signal * 10 + occasion_bonus
        commercial_score += random.uniform(-5, 5)
        commercial_score = max(0, min(100, commercial_score))

        return ScoreResult(
            score=round(commercial_score, 2),
            breakdown={
                "category_baseline": base,
                "season_multiplier": round(season_mult, 2),
                "trend_signal": round(trend_signal, 2),
                "occasion_bonus": occasion_bonus,
            },
            confidence=0.65,
        )
