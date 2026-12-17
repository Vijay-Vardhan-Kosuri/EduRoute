from django.urls import path

from apps.reports.views import (
    AllocationExportReportView,
    DashboardAnalyticsView,
    FinanceSummaryReportView,
    RouteUtilizationReportView,
)

urlpatterns = [
    path("dashboard/", DashboardAnalyticsView.as_view(), name="reports-dashboard"),
    path(
        "route-utilization/", RouteUtilizationReportView.as_view(), name="reports-route-utilization"
    ),
    path("finance-summary/", FinanceSummaryReportView.as_view(), name="reports-finance-summary"),
    path(
        "allocations/export/",
        AllocationExportReportView.as_view(),
        name="reports-allocations-export",
    ),
]
