from typing import Annotated

from fastapi import Depends, FastAPI, Query

from src.api.dependencies import get_analytics_service
from src.api.service import AnalyticsService

app = FastAPI(
    title="Customer 360 Analytics API",
    version="1.0.0",
    description="Analytics services backed by the Customer 360 PostgreSQL warehouse.",
)

Service = Annotated[AnalyticsService, Depends(get_analytics_service)]


@app.get("/", tags=["system"])
def root() -> dict[str, str]:
    return {"name": "Customer 360 Analytics API", "docs": "/docs"}


@app.get("/health", tags=["system"])
def health(service: Service) -> dict:
    overview = service.overview()
    return {"status": "healthy", "warehouse": overview}


@app.get("/kpis/overview", tags=["kpis"])
def overview(service: Service) -> dict:
    return service.overview()


@app.get("/kpis/revenue", tags=["kpis"])
def revenue(
    service: Service,
    months: int = Query(12, ge=2, le=36),
) -> dict:
    return service.revenue(months)


@app.get("/kpis/retention", tags=["kpis"])
def retention(
    service: Service,
    period_months: int = Query(6, ge=1, le=24),
) -> dict:
    return service.retention(period_months)


@app.get("/kpis/churn", tags=["kpis"])
def churn(
    service: Service,
    period_months: int = Query(6, ge=1, le=24),
) -> dict:
    return service.churn(period_months)


@app.get("/kpis/support", tags=["kpis"])
def support(service: Service) -> dict:
    return service.support_kpis()


@app.get("/customers/top", tags=["customers"])
def top_customers(
    service: Service,
    limit: int = Query(10, ge=1, le=100),
) -> list[dict]:
    return service.top_customers(limit)


@app.get("/analytics/customer-segments", tags=["analytics"])
def customer_segments(service: Service) -> dict:
    return service.customer_segments()


@app.get("/analytics/lifetime-value", tags=["analytics"])
def lifetime_value(
    service: Service,
    limit: int = Query(20, ge=1, le=100),
) -> dict:
    return service.lifetime_value(limit)

