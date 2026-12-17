import React from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { tripsApi } from "../../api/endpoints";
import {
  Button,
  Card,
  LoadingState,
  PageHeader,
  StatusBadge,
} from "../../components/ui";
import { PermissionGate } from "../../permissions/rbac";

export const TripsPage: React.FC = () => {
  const qc = useQueryClient();
  const { data, isLoading } = useQuery({
    queryKey: ["trips"],
    queryFn: async () => (await tripsApi.list()).data,
    refetchInterval: 15000,
  });

  const actionMutation = useMutation({
    mutationFn: ({
      id,
      action,
    }: {
      id: string;
      action: "start" | "pause" | "resume" | "complete" | "cancel";
    }) => tripsApi.action(id, action),
    onSuccess: () => void qc.invalidateQueries({ queryKey: ["trips"] }),
  });

  return (
    <div>
      <PageHeader
        title="Trips & Daily Dispatch"
        subtitle="Schedule and operate daily morning pickup and afternoon drop-off trips."
      />
      <Card>
        {isLoading ? (
          <LoadingState />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-border text-muted uppercase">
                  <th className="py-2.5 px-2">Trip Code</th>
                  <th className="py-2.5 px-2">Route</th>
                  <th className="py-2.5 px-2">Vehicle</th>
                  <th className="py-2.5 px-2">Driver</th>
                  <th className="py-2.5 px-2">Date</th>
                  <th className="py-2.5 px-2">Status</th>
                  <th className="py-2.5 px-2 text-right">Controls</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {data?.results.map((t) => (
                  <tr key={t.id} className="hover:bg-canvas/60">
                    <td className="py-2.5 px-2 font-mono">{t.trip_code}</td>
                    <td className="py-2.5 px-2 font-medium text-ink">
                      {t.route_code}
                    </td>
                    <td className="py-2.5 px-2">{t.vehicle_code}</td>
                    <td className="py-2.5 px-2">{t.driver_name}</td>
                    <td className="py-2.5 px-2">{t.service_date}</td>
                    <td className="py-2.5 px-2">
                      <StatusBadge status={t.status} />
                      {t.delay_minutes > 0 && (
                        <span className="ml-1.5 text-[11px] text-orange-700">
                          +{t.delay_minutes}m
                        </span>
                      )}
                    </td>
                    <td className="py-2.5 px-2 text-right">
                      <PermissionGate permission="trips.operate">
                        <div className="inline-flex gap-1.5">
                          {t.status === "scheduled" && (
                            <Button
                              size="sm"
                              onClick={() =>
                                actionMutation.mutate({
                                  id: t.id,
                                  action: "start",
                                })
                              }
                            >
                              Start
                            </Button>
                          )}
                          {t.status === "in_progress" && (
                            <>
                              <Button
                                size="sm"
                                variant="secondary"
                                onClick={() =>
                                  actionMutation.mutate({
                                    id: t.id,
                                    action: "pause",
                                  })
                                }
                              >
                                Pause
                              </Button>
                              <Button
                                size="sm"
                                onClick={() =>
                                  actionMutation.mutate({
                                    id: t.id,
                                    action: "complete",
                                  })
                                }
                              >
                                Complete
                              </Button>
                            </>
                          )}
                          {t.status === "paused" && (
                            <Button
                              size="sm"
                              onClick={() =>
                                actionMutation.mutate({
                                  id: t.id,
                                  action: "resume",
                                })
                              }
                            >
                              Resume
                            </Button>
                          )}
                        </div>
                      </PermissionGate>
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
