from typing import Any, Dict, List

from app.ai_engine.readiness_predictor import assess_job_readiness


class PredictionService:
    def predict_readiness(
        self,
        target_role_title: str,
        ats_result: Dict[str, Any],
        match_result: Dict[str, Any],
        sections: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        return assess_job_readiness(
            target_role_title=target_role_title,
            ats_result=ats_result,
            match_result=match_result,
            sections=sections,
        )
