from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ai_engine.resume_parser import parse_resume_sections
from app.ai_engine.skill_extractor import extract_keywords_from_job_description
from app.models.analysis import AnalysisHistory, ResumeAnalysis
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.job_repository import JobRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas.analysis import (
    AnalysisHistoryItemSchema,
    AnalyzeResumeRequest,
    DashboardStatsResponse,
    ResumeAnalysisResponse,
)
from app.schemas.job import JobDescriptionCreate
from app.services.ats_service import ATSService
from app.services.job_matching_service import JobMatchingService
from app.services.prediction_service import PredictionService
from app.services.recommendation_service import RecommendationService


class AnalysisService:
    def __init__(self, db: Session):
        self.db = db
        self.analysis_repo = AnalysisRepository(db)
        self.resume_repo = ResumeRepository(db)
        self.job_repo = JobRepository(db)
        self.job_service = JobMatchingService(db)
        self.ats_service = ATSService()
        self.prediction_service = PredictionService()
        self.recommendation_service = RecommendationService()

    def run_analysis(self, user_id: int, payload: AnalyzeResumeRequest) -> ResumeAnalysis:
        resume = self.resume_repo.get_by_id_and_user(payload.resume_id, user_id)
        if not resume:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume not found or you do not have access to it.",
            )

        self.job_service.ensure_default_roles()

        job_role = None
        if payload.job_role_id:
            job_role = self.job_repo.get_role_by_id(payload.job_role_id)
            if not job_role:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Selected job role not found.",
                )

        job_description = None
        jd_text: Optional[str] = None
        if payload.job_description_id:
            job_description = self.job_repo.get_description_by_id_and_user(
                payload.job_description_id, user_id
            )
            if not job_description:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Job description not found.",
                )
            jd_text = job_description.raw_text
        elif payload.job_description_text and len(payload.job_description_text.strip()) >= 20:
            jd_text = payload.job_description_text.strip()
            job_description = self.job_service.create_job_description(
                user_id=user_id,
                payload=JobDescriptionCreate(
                    job_role_id=job_role.id if job_role else None,
                    custom_role_title=payload.custom_role_title,
                    raw_text=jd_text,
                ),
            )

        target_role_title = (
            payload.custom_role_title.strip()
            if payload.custom_role_title and payload.custom_role_title.strip()
            else (job_role.title if job_role else "Software Engineer")
        )

        if job_role:
            required_skills = list(job_role.required_skills or [])
            preferred_skills = list(job_role.preferred_skills or [])
            role_keywords = list(job_role.keywords or [])
            education_reqs = list(job_role.education_requirements or [])
        else:
            required_skills = extract_keywords_from_job_description(jd_text or target_role_title, limit=10)
            preferred_skills = []
            role_keywords = extract_keywords_from_job_description(jd_text or target_role_title, limit=20)
            education_reqs = ["Bachelor", "B.Tech", "Computer Science"]

        match_result = self.job_service.match(
            resume_text=resume.extracted_text,
            target_role_title=target_role_title,
            required_skills=required_skills,
            preferred_skills=preferred_skills,
            role_keywords=role_keywords,
            job_description_text=jd_text,
        )

        parsed = parse_resume_sections(
            text=resume.extracted_text,
            target_role_title=target_role_title,
            role_keywords=match_result["all_target_keywords"],
            matched_keywords=match_result["matched_keywords"],
            missing_keywords=match_result["missing_keywords"],
        )

        ats_result = self.ats_service.score_resume(
            sections=parsed["sections"],
            match_result=match_result,
            education_requirements=education_reqs,
            resume_text=resume.extracted_text,
        )

        readiness = self.prediction_service.predict_readiness(
            target_role_title=target_role_title,
            ats_result=ats_result,
            match_result=match_result,
            sections=parsed["sections"],
        )

        recommendations = self.recommendation_service.generate_recommendations(
            target_role_title=target_role_title,
            sections=parsed["sections"],
            match_result=match_result,
            ats_result=ats_result,
        )

        analysis_data = {
            "user_id": user_id,
            "resume_id": resume.id,
            "job_role_id": job_role.id if job_role else None,
            "job_description_id": job_description.id if job_description else None,
            "target_role_title": target_role_title,
            "ats_score": ats_result["ats_score"],
            "score_label": ats_result["score_label"],
            "readiness_score": readiness["readiness_score"],
            "readiness_category": readiness["readiness_category"],
            "readiness_explanation": readiness["readiness_explanation"],
            "section_analysis": parsed["sections"],
            "scoring_methodology": ats_result["scoring_methodology"],
        }

        ats_detail_data = {
            "keyword_match_score": ats_result["keyword_match_score"],
            "technical_skills_score": ats_result["technical_skills_score"],
            "project_relevance_score": ats_result["project_relevance_score"],
            "education_match_score": ats_result["education_match_score"],
            "experience_relevance_score": ats_result["experience_relevance_score"],
            "resume_structure_score": ats_result["resume_structure_score"],
            "readability_formatting_score": ats_result["readability_formatting_score"],
            "matched_keywords": ats_result["matched_keywords"],
            "missing_keywords": ats_result["missing_keywords"],
            "explanation": ats_result["explanation"],
        }

        return self.analysis_repo.create_full_analysis(
            analysis_data=analysis_data,
            ats_detail_data=ats_detail_data,
            skills_data=match_result["skill_items"],
            recommendations_data=recommendations,
            resume_filename=resume.original_filename,
        )

    def get_analysis(self, analysis_id: int, user_id: int) -> ResumeAnalysis:
        analysis = self.analysis_repo.get_by_id_and_user(analysis_id, user_id)
        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found.",
            )
        return analysis

    def get_history(self, user_id: int) -> List[AnalysisHistory]:
        return self.analysis_repo.list_history_by_user(user_id)

    def get_dashboard_stats(self, user_id: int) -> DashboardStatsResponse:
        history = self.analysis_repo.list_history_by_user(user_id, limit=50)
        total_uploaded = self.resume_repo.count_by_user(user_id)
        total_analyzed = len(history)

        if total_analyzed > 0:
            latest = history[0]
            avg_score = round(sum(h.ats_score for h in history) / total_analyzed, 1)
            trend = [
                {
                    "date": h.created_at.strftime("%b %d"),
                    "ats_score": h.ats_score,
                    "role": h.target_role_title,
                }
                for h in reversed(history[:10])
            ]
            return DashboardStatsResponse(
                total_resumes_analyzed=total_analyzed,
                total_resumes_uploaded=total_uploaded,
                latest_ats_score=latest.ats_score,
                average_ats_score=avg_score,
                latest_readiness_category=latest.readiness_category,
                latest_target_role=latest.target_role_title,
                latest_analysis_id=latest.analysis_id,
                recent_analyses=[AnalysisHistoryItemSchema.model_validate(h) for h in history[:8]],
                score_trend=trend,
            )

        return DashboardStatsResponse(
            total_resumes_analyzed=0,
            total_resumes_uploaded=total_uploaded,
            recent_analyses=[],
            score_trend=[],
        )

    @staticmethod
    def to_response(analysis: ResumeAnalysis) -> ResumeAnalysisResponse:
        resp = ResumeAnalysisResponse.model_validate(analysis)
        resp.resume_filename = analysis.resume.original_filename if analysis.resume else ""
        return resp
