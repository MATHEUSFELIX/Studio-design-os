from app.agents.base import BaseAgent, ScoreResult


class LearningAgent(BaseAgent):
    """Compares predicted vs actual outcomes and triggers model recalibration.

    Mock: basic MAPE calculation structure.
    Real: Thompson sampling + segment-specific recalibration.
    """
    name = "learning_agent"

    async def evaluate(self, design_data: dict) -> ScoreResult:
        predicted = design_data.get("predicted_sell_through", 0)
        actual = design_data.get("actual_sell_through")

        if actual is None:
            return ScoreResult(score=0, breakdown={"status": "no_actual_data"})

        error = abs(predicted - actual)
        mape = (error / max(actual, 0.01)) * 100

        needs_retrain = mape > 30

        return ScoreResult(
            score=round(100 - min(mape, 100), 2),
            breakdown={
                "predicted": round(predicted, 4),
                "actual": round(actual, 4),
                "error": round(error, 4),
                "mape": round(mape, 2),
                "needs_retrain": needs_retrain,
            },
            confidence=0.80 if not needs_retrain else 0.50,
        )
