from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.services.analysis_service import AnalysisService
from app.utils.report_generator import generate_analysis_pdf_report


router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/{analysis_id}/download")
def download_analysis_report(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    analysis = AnalysisService(db).get_analysis(analysis_id, current_user.id)
    pdf_bytes = generate_analysis_pdf_report(
        analysis=analysis,
        candidate_name=current_user.full_name,
        candidate_email=current_user.email,
    )
    filename = f"CareerPath_AI_Report_{analysis.id}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
