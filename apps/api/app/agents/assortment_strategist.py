import random
from app.agents.base import BaseAgent, ScoreResult


class AssortmentStrategistAgent(BaseAgent):
    """Recommends collection mix using optimization.

    Mock: heuristic-based scenario generation.
    Real: linear programming with scipy.optimize.
    """
    name = "assortment_strategist"

    async def evaluate(self, design_data: dict) -> ScoreResult:
        # This agent works at collection level, not individual design
        return ScoreResult(score=0, breakdown={}, confidence=0)

    async def generate_scenarios(
        self,
        designs_with_scores: list[dict],
        constraints: dict,
    ) -> list[dict]:
        total_skus = constraints.get("total_skus", 45)
        target_margin = constraints.get("target_margin_pct", 42)
        target_hit = constraints.get("target_hit_rate_pct", 70)
        novelty_min = constraints.get("novelty_ratio_min", 0.20)

        # Sort designs by composite score
        sorted_designs = sorted(designs_with_scores, key=lambda d: d.get("composite_score", 0), reverse=True)

        scenarios = []
        for name, sku_mult, margin_adj, hit_adj, risk_adj in [
            ("conservative", 0.78, 2, -2, -5),
            ("base", 1.0, 0, 0, 0),
            ("aggressive", 1.22, -3, 2, 5),
        ]:
            n_skus = int(total_skus * sku_mult)
            selected = sorted_designs[:n_skus]

            hero = max(1, int(n_skus * 0.15))
            core = max(1, int(n_skus * 0.45))
            test = max(1, int(n_skus * 0.25))
            editorial = n_skus - hero - core - test

            scenarios.append({
                "name": name,
                "total_skus": n_skus,
                "projected_margin_pct": round(target_margin + margin_adj + random.uniform(-1, 1), 1),
                "projected_hit_rate_pct": round(target_hit + hit_adj + random.uniform(-2, 2), 1),
                "projected_markdown_risk": round(12 + risk_adj + random.uniform(-2, 2), 1),
                "projected_revenue": round(n_skus * 300 * (target_hit + hit_adj) / 100 * 1000, 0),
                "mix": {"hero": hero, "core": core, "test": test, "editorial": editorial},
            })

        return scenarios
