import React from "react";
import { useQuery } from "@tanstack/react-query";
import { routesApi } from "../../api/endpoints";
import {
  Card,
  LoadingState,
  PageHeader,
  StatusBadge,
} from "../../components/ui";

export const RoutesPage: React.FC = () => {
  const { data, isLoading } = useQuery({
    queryKey: ["routes"],
    queryFn: async () => (await routesApi.list()).data,
  });

  return (
    <div>
      <PageHeader
        title="Transport Routes"
        subtitle="Route corridors, assigned buses, drivers, stops sequence, and seat capacity."
      />
      {isLoading ? (
        <LoadingState />
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {data?.results.map((r) => {
            const pct = r.seat_capacity
              ? Math.round((r.occupied_seats / r.seat_capacity) * 100)
              : 0;
            return (
              <Card
                key={r.id}
                title={`${r.code} — ${r.name}`}
                subtitle={`${r.start_point} → ${r.end_point} · ${r.distance_km} km · ~${r.estimated_duration_minutes} mins`}
                actions={
                  <StatusBadge status={r.is_active ? "active" : "inactive"} />
                }
              >
                <div className="grid grid-cols-3 gap-2 text-xs mb-3">
                  <div>
                    <div className="text-muted">Vehicle</div>
                    <div className="font-medium text-ink">
                      {r.vehicle_code || "Unassigned"}
                    </div>
                  </div>
                  <div>
                    <div className="text-muted">Driver</div>
                    <div className="font-medium text-ink">
                      {r.driver_name || "Unassigned"}
                    </div>
                  </div>
                  <div>
                    <div className="text-muted">Attendant</div>
                    <div className="font-medium text-ink">
                      {r.attendant_name || "Unassigned"}
                    </div>
                  </div>
                </div>
                <div className="mb-3">
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-muted">Seat Utilization</span>
                    <span className="font-medium tabular-nums">
                      {r.occupied_seats}/{r.seat_capacity} ({pct}%)
                    </span>
                  </div>
                  <div className="h-2 bg-canvas rounded border border-border overflow-hidden">
                    <div
                      className="h-full bg-brand-500"
                      style={{ width: `${Math.min(100, pct)}%` }}
                    />
                  </div>
                </div>
                <div className="pt-2 border-t border-border">
                  <div className="text-[11px] font-medium uppercase text-muted mb-1.5">
                    Ordered Stops ({r.stops?.length || 0})
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {(r.stops || []).map((st) => (
                      <span
                        key={st.id}
                        className="px-2 py-0.5 text-xs bg-canvas border border-border rounded"
                      >
                        {st.sequence_order}. {st.stop_name}
                      </span>
                    ))}
                  </div>
                </div>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
};
