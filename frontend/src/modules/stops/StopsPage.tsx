import React from "react";
import { useQuery } from "@tanstack/react-query";
import { stopsApi } from "../../api/endpoints";
import {
  Card,
  LoadingState,
  PageHeader,
  StatusBadge,
} from "../../components/ui";

export const StopsPage: React.FC = () => {
  const { data, isLoading } = useQuery({
    queryKey: ["stops"],
    queryFn: async () => (await stopsApi.list()).data,
  });

  return (
    <div>
      <PageHeader
        title="Bus Stops"
        subtitle="Configured pickup and drop-off stops with GPS coordinates and schedules."
      />
      <Card>
        {isLoading ? (
          <LoadingState />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-border text-muted uppercase">
                  <th className="py-2.5 px-2">Code</th>
                  <th className="py-2.5 px-2">Stop Name</th>
                  <th className="py-2.5 px-2">Zone</th>
                  <th className="py-2.5 px-2">Coordinates</th>
                  <th className="py-2.5 px-2">Pickup / Drop</th>
                  <th className="py-2.5 px-2">Students</th>
                  <th className="py-2.5 px-2">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {data?.results.map((s) => (
                  <tr key={s.id} className="hover:bg-canvas/60">
                    <td className="py-2.5 px-2 font-mono">{s.code}</td>
                    <td className="py-2.5 px-2 font-medium text-ink">
                      {s.name}
                    </td>
                    <td className="py-2.5 px-2">{s.zone || "—"}</td>
                    <td className="py-2.5 px-2 font-mono text-[11px]">
                      {s.latitude}, {s.longitude}
                    </td>
                    <td className="py-2.5 px-2">
                      {s.default_pickup_time || "—"} /{" "}
                      {s.default_dropoff_time || "—"}
                    </td>
                    <td className="py-2.5 px-2 tabular-nums">
                      {s.student_count}
                    </td>
                    <td className="py-2.5 px-2">
                      <StatusBadge
                        status={s.is_active ? "active" : "inactive"}
                      />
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
