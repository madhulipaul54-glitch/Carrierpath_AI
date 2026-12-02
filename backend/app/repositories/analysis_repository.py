from typing import Dict, List, Optional
from sqlalchemy.orm import Session, joinedload

from app.models.analysis import (
    AnalysisHistory,
    ATSScoreDetail,
    Recommendation,
    ResumeAnalysis,
    Skill,
)


class AnalysisRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_full_analysis(
        self,
        analysis_data: Dict,
        ats_detail_data: Dict,
        skills_data: List[Dict],
        recommendations_data: List[Dict],
        resume_filename: str,
    ) -> ResumeAnalysis:
        analysis = ResumeAnalysis(**analysis_data)
        self.db.add(analysis)
        self.db.flush()

        detail = ATSScoreDetail(analysis_id=analysis.id, **ats_detail_data)
        self.db.add(detail)

        for sk in skills_data:
            self.db.add(Skill(analysis_id=analysis.id, **sk))

        for rec in recommendations_data:
            self.db.add(Recommendation(analysis_id=analysis.id, **rec))

        history = AnalysisHistory(
            user_id=analysis.user_id,
            analysis_id=analysis.id,
            resume_filename=resume_filename,
            target_role_title=analysis.target_role_title,
            ats_score=analysis.ats_score,
            readiness_category=analysis.readiness_category,
        )
        self.db.add(history)

        self.db.commit()
        return self.get_by_id_and_user(analysis.id, analysis.user_id)

    def get_by_id_and_user(self, analysis_id: int, user_id: int) -> Optional[ResumeAnalysis]:
        return (
            self.db.query(ResumeAnalysis)
            .options(
                joinedload(ResumeAnalysis.resume),
                joinedload(ResumeAnalysis.ats_detail),
                joinedload(ResumeAnalysis.skills),
                joinedload(ResumeAnalysis.recommendations),
            )
            .filter(ResumeAnalysis.id == analysis_id, ResumeAnalysis.user_id == user_id)
            .first()
        )

    def list_history_by_user(self, user_id: int, limit: int = 50) -> List[AnalysisHistory]:
        return (
            self.db.query(AnalysisHistory)
            .filter(AnalysisHistory.user_id == user_id)
            .order_by(AnalysisHistory.created_at.desc())
            .limit(limit)
            .all()
        )

    def list_analyses_by_user(self, user_id: int) -> List[ResumeAnalysis]:
        return (
            self.db.query(ResumeAnalysis)
            .options(joinedload(ResumeAnalysis.resume))
            .filter(ResumeAnalysis.user_id == user_id)
            .order_by(ResumeAnalysis.created_at.desc())
            .all()
        )
