from fastapi import APIRouter

from app.api.routes.health import router as health_router
from app.api.routes.library_export import router as library_export_router
from app.api.routes.model_usage import router as model_usage_router
from app.api.routes.question_groups import router as question_groups_router
from app.api.routes.reflections import router as reflections_router
from app.api.routes.retries import router as retries_router
from app.api.routes.review_tasks import router as review_tasks_router
from app.api.routes.sessions import router as sessions_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["system"])
api_router.include_router(model_usage_router, tags=["model-usage"])
api_router.include_router(sessions_router, tags=["sessions"])
api_router.include_router(question_groups_router, tags=["question-groups"])
api_router.include_router(reflections_router, tags=["reflections"])
api_router.include_router(review_tasks_router, tags=["review-tasks"])
api_router.include_router(retries_router, tags=["retries"])
api_router.include_router(library_export_router, tags=["export"])
