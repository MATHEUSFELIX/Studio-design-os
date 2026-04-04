import random
from app.agents.base import BaseAgent, ScoreResult


class RiskAssessmentAgent(BaseAgent):
    """Estimates return risk + markdown risk + cannibalization + production complexity.

    Mock: rule-based estimation.
    Real: causal inference (DiD, RDD, IPW).
    """
    name = "risk_assessment"

    MATERIAL_RETURN_RISK = {
        "silk": 0.35, "wool": 0.20, "cotton": 0.12,
        "polyester": 0.15, "denim": 0.10, "linen": 0.18,
    }

    async def evaluate(self, design_data: dict) -> ScoreResult:
        attrs = design_data.get("attributes", {})
        tecido = attrs.get("tecido_primario", "cotton")
        sazonalidade = attrs.get("sazonalidade", "all-year")
        silhueta = attrs.get("silhueta", "straight")

        # Return risk based on material
        return_risk = self.MATERIAL_RETURN_RISK.get(tecido, 0.15)
        return_risk += random.uniform(-0.05, 0.05)

        # Markdown risk based on seasonality
        markdown_risk = 0.10 if sazonalidade == "all-year" else 0.20
        markdown_risk += random.uniform(-0.05, 0.08)

        # Cannibalization (mock — would need collection context)
        cannibalization = random.uniform(0.05, 0.25)

        # Production complexity
        complex_silhouetas = {"wrap", "asymmetric", "deconstructed"}
        complexity = 0.30 if silhueta in complex_silhouetas else 0.10
        complexity += random.uniform(-0.05, 0.1)

        risk_score = (
            0.40 * return_risk +
            0.35 * markdown_risk +
            0.15 * cannibalization +
            0.10 * complexity
        ) * 100

        risk_score = max(0, min(100, risk_score))

        return ScoreResult(
            score=round(risk_score, 2),
            breakdown={
                "return_risk": round(return_risk * 100, 1),
                "markdown_risk": round(markdown_risk * 100, 1),
                "cannibalization": round(cannibalization * 100, 1),
                "complexity_risk": round(complexity * 100, 1),
            },
            confidence=0.60,
        )
