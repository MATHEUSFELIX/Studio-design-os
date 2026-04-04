import random
from app.agents.base import BaseAgent, ScoreResult


class ConceptScoringAgent(BaseAgent):
    """Measures originality + visual coherence + complexity.

    Mock: generates scores based on design attributes.
    Real: uses CLIP embeddings + Qdrant similarity search.
    """
    name = "concept_scoring"

    async def evaluate(self, design_data: dict) -> ScoreResult:
        attrs = design_data.get("attributes", {})

        # Mock originality based on category novelty
        category_novelty = {
            "dresses": 0.65, "tops": 0.55, "bottoms": 0.50,
            "outerwear": 0.70, "accessories": 0.60,
        }
        originality = category_novelty.get(attrs.get("categoria", ""), 0.55)
        originality += random.uniform(-0.1, 0.15)
        originality = max(0, min(1, originality))

        coherence = random.uniform(0.6, 0.9)
        complexity = random.uniform(0.4, 0.8)

        creative_score = (0.50 * originality + 0.35 * coherence + 0.15 * complexity) * 100

        return ScoreResult(
            score=round(creative_score, 2),
            breakdown={
                "originality": round(originality * 100, 1),
                "coherence": round(coherence * 100, 1),
                "complexity": round(complexity * 100, 1),
            },
            confidence=0.75,
        )
