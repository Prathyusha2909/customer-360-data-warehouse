from fastapi.testclient import TestClient

from src.api.dependencies import get_analytics_service
from src.api.main import app


class StubAnalyticsService:
    def overview(self):
        return {"total_revenue": 1000.0, "total_orders": 10}

    def revenue(self, months):
        return {"requested_months": months, "series": []}

    def retention(self, period_months):
        return {"period_months": period_months, "retention_rate_pct": 75.0}

    def churn(self, period_months):
        return {"period_months": period_months, "churn_rate_pct": 25.0}

    def support_kpis(self):
        return {"total_tickets": 20, "customer_satisfaction_score": 4.4}

    def top_customers(self, limit):
        return [{"customer_id": "C00001", "lifetime_value": 900.0}][:limit]

    def customer_segments(self):
        return {"method": "behavioral RFM rules", "segments": []}

    def lifetime_value(self, limit):
        return {"summary": {"average_clv": 500.0}, "customers": []}


def override_service():
    return StubAnalyticsService()


app.dependency_overrides[get_analytics_service] = override_service
client = TestClient(app)


def test_health_and_requested_routes():
    assert client.get("/health").status_code == 200
    assert client.get("/kpis/revenue?months=6").json()["requested_months"] == 6
    assert client.get("/kpis/retention?period_months=3").status_code == 200
    assert client.get("/kpis/churn").json()["churn_rate_pct"] == 25.0
    assert client.get("/customers/top?limit=5").status_code == 200
    assert client.get("/analytics/customer-segments").status_code == 200
    assert client.get("/analytics/lifetime-value").status_code == 200


def test_query_parameter_validation():
    assert client.get("/kpis/revenue?months=1").status_code == 422
    assert client.get("/customers/top?limit=101").status_code == 422

