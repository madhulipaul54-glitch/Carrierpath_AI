from typing import Any, Dict, List

from app.ai_engine.ats_scorer import calculate_ats_score


class ATSService:
    def score_resume(
        self,
        sections: List[Dict[str, Any]],
        match_result: Dict[str, Any],
        education_requirements: List[str],
        resume_text: str,
    ) -> Dict[str, Any]:
        return calculate_ats_score(
            sections=sections,
            match_result=match_result,
            education_requirements=education_requirements,
            resume_text=resume_text,
        )
