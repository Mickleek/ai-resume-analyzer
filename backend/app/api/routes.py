from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.api.deps import get_analysis_service, get_parser_service, get_repository
from app.database.repositories import ResumeRepository
from app.schemas.analysis import AnalysisRequest, AnalysisResponse, AnalysisSummary
from app.schemas.file import UploadResponse
from app.schemas.history import HistoryResponse
from app.services.analysis_service import AnalysisService
from app.services.parser_service import ParserService


router = APIRouter(tags=["Resume analysis"])


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    parser_service: ParserService = Depends(get_parser_service),
    repository: ResumeRepository = Depends(get_repository),
) -> UploadResponse:
    extracted_text, storage_path = await parser_service.extract_and_store(file)
    stored_file = await repository.create_file(
        filename=file.filename or "resume",
        content_type=file.content_type or "application/octet-stream",
        storage_path=storage_path,
        extracted_text=extracted_text,
    )
    return UploadResponse.model_validate(stored_file)


@router.post("/analyze", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def analyze_resume(
    request: AnalysisRequest,
    analysis_service: AnalysisService = Depends(get_analysis_service),
) -> AnalysisResponse:
    analysis = await analysis_service.analyze_resume(request)
    return AnalysisResponse.model_validate(analysis)


@router.get("/history", response_model=list[AnalysisSummary])
async def get_history(
    limit: int = 50,
    offset: int = 0,
    repository: ResumeRepository = Depends(get_repository),
) -> list[AnalysisSummary]:
    analyses = await repository.list_analyses(limit=limit, offset=offset)
    return [AnalysisSummary.model_validate(item) for item in analyses]


@router.get("/history/events", response_model=list[HistoryResponse])
async def get_history_events(
    limit: int = 50,
    offset: int = 0,
    repository: ResumeRepository = Depends(get_repository),
) -> list[HistoryResponse]:
    events = await repository.list_history(limit=limit, offset=offset)
    return [HistoryResponse.model_validate(item) for item in events]


@router.get("/analysis/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(
    analysis_id: int,
    repository: ResumeRepository = Depends(get_repository),
) -> AnalysisResponse:
    analysis = await repository.get_analysis(analysis_id)
    if not analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")
    await repository.add_history(analysis_id, "analysis_viewed", {"source": "api"})
    return AnalysisResponse.model_validate(analysis)


@router.delete("/analysis/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_analysis(
    analysis_id: int,
    repository: ResumeRepository = Depends(get_repository),
) -> None:
    deleted = await repository.delete_analysis(analysis_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")

