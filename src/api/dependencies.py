from src.api.database import get_engine
from src.api.service import AnalyticsService


def get_analytics_service() -> AnalyticsService:
    return AnalyticsService(get_engine())

