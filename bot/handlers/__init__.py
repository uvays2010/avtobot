from aiogram import Router

from .start import router as start_router
from .vehicles import router as vehicles_router
from .fuel import router as fuel_router
from .maintenance import router as maintenance_router
from .expenses import router as expenses_router
from .reminders import router as reminders_router
from .stats import router as stats_router
from .services import router as services_router
from .admin import router as admin_router


def setup_routers() -> Router:
    router = Router()
    for item in (
        start_router,
        vehicles_router,
        fuel_router,
        maintenance_router,
        expenses_router,
        reminders_router,
        stats_router,
        services_router,
        admin_router,
    ):
        router.include_router(item)
    return router
