import React from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { maintenanceApi } from "../../api/endpoints";
import {
  Button,
  Card,
  LoadingState,
  PageHeader,
  StatusBadge,
} from "../../components/ui";
import { PermissionGate } from "../../permissions/rbac";

export const MaintenancePage: React.FC = () => {
  const qc = useQueryClient();
  const { data, isLoading } = useQuery({
    queryKey: ["maintenance"],
    queryFn: async () => (await maintenanceApi.list()).data,
  });

  const actionMutation = useMutation({
    mutationFn: ({ id, op }: { id: string; op: "start" | "complete" }) =>
      op === "start" ? maintenanceApi.start(id) : maintenanceApi.complete(id),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["maintenance"] });
      void qc.invalidateQueries({ queryKey: ["vehicles"] });
    },
  });

  return (
    <div>
      <PageHeader
        title="Vehicle Maintenance"
        subtitle="Preventive servicing, repairs, and automatic vehicle availability locking."
      />
      <Card>
        {isLoading ? (
          <LoadingState />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-border text-muted uppercase">
                  <th className="py-2.5 px-2">Vehicle</th>
                  <th className="py-2.5 px-2">Title</th>
                  <th className="py-2.5 px-2">Type</th>
                  <th className="py-2.5 px-2">Scheduled</th>
                  <th className="py-2.5 px-2">Vendor</th>
                  <th className="py-2.5 px-2">Cost</th>
                  <th className="py-2.5 px-2">Status</th>
                  <th className="py-2.5 px-2 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {data?.results.map((m) => (
                  <tr key={m.id}>
                    <td className="py-2.5 px-2 font-semibold">
                      {m.vehicle_code}
                    </td>
                    <td className="py-2.5 px-2 text-ink">{m.title}</td>
                    <td className="py-2.5 px-2 capitalize">
                      {m.maintenance_type}
                    </td>
                    <td className="py-2.5 px-2">{m.scheduled_date}</td>
                    <td className="py-2.5 px-2">{m.vendor || "—"}</td>
                    <td className="py-2.5 px-2 tabular-nums">
                      ₹{Number(m.cost).toLocaleString()}
                    </td>
                    <td className="py-2.5 px-2">
                      <StatusBadge status={m.status} />
                    </td>
                    <td className="py-2.5 px-2 text-right">
                      <PermissionGate permission="maintenance.manage">
                        {m.status === "scheduled" && (
                          <Button
                            size="sm"
                            variant="secondary"
                            onClick={() =>
                              actionMutation.mutate({ id: m.id, op: "start" })
                            }
                          >
                            Start Service
                          </Button>
                        )}
                        {m.status === "in_progress" && (
                          <Button
                            size="sm"
                            onClick={() =>
                              actionMutation.mutate({
                                id: m.id,
                                op: "complete",
                              })
                            }
                          >
                            Mark Completed
                          </Button>
                        )}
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
