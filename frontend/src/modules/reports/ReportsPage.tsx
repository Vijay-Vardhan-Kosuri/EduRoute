import React from "react";
import { useQuery } from "@tanstack/react-query";
import { Download } from "lucide-react";
import { dashboardApi } from "../../api/endpoints";
import { Button, Card, LoadingState, PageHeader } from "../../components/ui";

export const ReportsPage: React.FC = () => {
  const { data: routeReport, isLoading } = useQuery({
    queryKey: ["report-route-util"],
    queryFn: async () => (await dashboardApi.getRouteUtilization()).data,
  });

  const downloadCsv = (path: string) => {
    const base = import.meta.env.VITE_API_BASE_URL || "/api/v1";
    window.open(`${base}${path}`, "_blank");
  };

  return (
    <div>
      <PageHeader
        title="Reports & Analytics"
        subtitle="Real-time operational reports generated directly from the database."
        actions={
          <>
            <Button
              size="sm"
              variant="secondary"
              onClick={() =>
                downloadCsv("/reports/route-utilization/?export=csv")
              }
            >
              <Download className="w-3.5 h-3.5" /> Export Routes CSV
            </Button>
            <Button
              size="sm"
              variant="secondary"
              onClick={() => downloadCsv("/reports/allocations/export/")}
            >
              <Download className="w-3.5 h-3.5" /> Export Allocations CSV
            </Button>
          </>
        }
      />

      <Card title="Route Utilization Report">
        {isLoading ? (
          <LoadingState />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-border text-muted uppercase">
                  <th className="py-2.5 px-2">Route</th>
                  <th className="py-2.5 px-2">Vehicle</th>
                  <th className="py-2.5 px-2">Driver</th>
                  <th className="py-2.5 px-2">Capacity</th>
                  <th className="py-2.5 px-2">Occupied</th>
                  <th className="py-2.5 px-2">Available</th>
                  <th className="py-2.5 px-2">Utilization</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {(routeReport?.results || []).map((row, i) => (
                  <tr key={i}>
                    <td className="py-2.5 px-2 font-medium">
                      {String(row.route_code)} — {String(row.route_name)}
                    </td>
                    <td className="py-2.5 px-2">{String(row.vehicle)}</td>
                    <td className="py-2.5 px-2">{String(row.driver)}</td>
                    <td className="py-2.5 px-2 tabular-nums">
                      {String(row.capacity)}
                    </td>
                    <td className="py-2.5 px-2 tabular-nums">
                      {String(row.occupied)}
                    </td>
                    <td className="py-2.5 px-2 tabular-nums">
                      {String(row.available)}
                    </td>
                    <td className="py-2.5 px-2 tabular-nums font-medium">
                      {String(row.utilization_pct)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
};
