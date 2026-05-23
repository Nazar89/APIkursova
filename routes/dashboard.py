from fastapi import APIRouter, HTTPException, Request
from models.dashboard_models import DashboardResponseModel
from services.dashboard_service import build_dashboard

router = APIRouter(
    prefix="/api/v1",
    tags=["Dashboard"]
)


@router.get(
    "/dashboard",
    response_model=DashboardResponseModel,
    summary="Отримати агреговані дані по місту"
)
async def get_dashboard(request: Request, city: str = "Lviv"):
    if not request.session.get("user"):
        raise HTTPException(status_code=401, detail="Потрібно увійти в систему")

    return await build_dashboard(city)