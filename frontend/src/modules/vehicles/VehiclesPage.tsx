import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus } from "lucide-react";
import { vehiclesApi } from "../../api/endpoints";
import { extractErrorMessage } from "../../api/client";
import {
  Button,
  Card,
  LoadingState,
  Modal,
  PageHeader,
  StatusBadge,
} from "../../components/ui";
import { PermissionGate } from "../../permissions/rbac";

export const VehiclesPage: React.FC = () => {
  const qc = useQueryClient();
  const [open, setOpen] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    fleet_code: "",
    registration_number: "",
    manufacturer: "Tata",
    model: "Starbus",
    seating_capacity: 36,
    fuel_type: "diesel",
  });

  const { data, isLoading } = useQuery({
    queryKey: ["vehicles"],
    queryFn: async () => (await vehiclesApi.list()).data,
  });

  const createMutation = useMutation({
    mutationFn: () => vehiclesApi.create(form),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["vehicles"] });
      setOpen(false);
    },
    onError: (err) => setError(extractErrorMessage(err)),
  });

  const statusMutation = useMutation({
    mutationFn: ({
      id,
      status,
    }: {
      id: string;
      status: "available" | "under_maintenance" | "out_of_service";
    }) => vehiclesApi.setStatus(id, status),
    onSuccess: () => void qc.invalidateQueries({ queryKey: ["vehicles"] }),
  });

  return (
    <div>
      <PageHeader
        title="Fleet & Vehicles"
        subtitle="Manage school buses, capacities, compliance expiry dates, and availability."
        actions={
          <PermissionGate permission="vehicles.manage">
            <Button size="sm" onClick={() => setOpen(true)}>
              <Plus className="w-4 h-4" /> Add Vehicle
            </Button>
          </PermissionGate>
        }
      />

      <Card>
        {isLoading ? (
          <LoadingState />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-border text-muted uppercase">
                  <th className="py-2.5 px-2">Fleet Code</th>
                  <th className="py-2.5 px-2">Registration</th>
                  <th className="py-2.5 px-2">Model</th>
                  <th className="py-2.5 px-2">Seats</th>
                  <th className="py-2.5 px-2">Fuel</th>
                  <th className="py-2.5 px-2">Status</th>
                  <th className="py-2.5 px-2">Compliance</th>
                  <th className="py-2.5 px-2 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {data?.results.map((v) => (
                  <tr key={v.id} className="hover:bg-canvas/60">
                    <td className="py-2.5 px-2 font-semibold text-ink">
                      {v.fleet_code}
                    </td>
                    <td className="py-2.5 px-2 font-mono">
                      {v.registration_number}
                    </td>
                    <td className="py-2.5 px-2">
                      {v.manufacturer} {v.model}
                    </td>
                    <td className="py-2.5 px-2 tabular-nums">
                      {v.seating_capacity}
                    </td>
                    <td className="py-2.5 px-2 capitalize">{v.fuel_type}</td>
                    <td className="py-2.5 px-2">
                      <StatusBadge status={v.status} />
                    </td>
                    <td className="py-2.5 px-2">
                      {v.has_expiring_documents ? (
                        <span className="text-amber-700 font-medium">
                          Expiring soon
                        </span>
                      ) : (
                        <span className="text-brand-700">Valid</span>
                      )}
                    </td>
                    <td className="py-2.5 px-2 text-right">
                      <PermissionGate permission="vehicles.manage">
                        {v.status === "available" ? (
                          <Button
                            size="sm"
                            variant="secondary"
                            onClick={() =>
                              statusMutation.mutate({
                                id: v.id,
                                status: "under_maintenance",
                              })
                            }
                          >
                            Mark Maintenance
                          </Button>
                        ) : v.status === "under_maintenance" ? (
                          <Button
                            size="sm"
                            variant="secondary"
                            onClick={() =>
                              statusMutation.mutate({
                                id: v.id,
                                status: "available",
                              })
                            }
                          >
                            Mark Available
                          </Button>
                        ) : null}
                      </PermissionGate>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>

      <Modal
        open={open}
        title="Register Vehicle"
        onClose={() => setOpen(false)}
      >
        {error && (
          <div className="mb-3 p-2 bg-red-50 border border-red-200 text-xs text-red-700 rounded">
            {error}
          </div>
        )}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            setError("");
            createMutation.mutate();
          }}
          className="space-y-3"
        >
          <div className="grid grid-cols-2 gap-3">
            <input
              required
              placeholder="Fleet Code (BUS-04)"
              value={form.fleet_code}
              onChange={(e) => setForm({ ...form, fleet_code: e.target.value })}
              className="px-3 py-2 text-sm border border-border rounded"
            />
            <input
              required
              placeholder="Registration Number"
              value={form.registration_number}
              onChange={(e) =>
                setForm({ ...form, registration_number: e.target.value })
              }
              className="px-3 py-2 text-sm border border-border rounded"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <input
              required
              placeholder="Manufacturer"
              value={form.manufacturer}
              onChange={(e) =>
                setForm({ ...form, manufacturer: e.target.value })
              }
              className="px-3 py-2 text-sm border border-border rounded"
            />
            <input
              required
              placeholder="Model"
              value={form.model}
              onChange={(e) => setForm({ ...form, model: e.target.value })}
              className="px-3 py-2 text-sm border border-border rounded"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <input
              required
              type="number"
              min={1}
              max={120}
              value={form.seating_capacity}
              onChange={(e) =>
                setForm({ ...form, seating_capacity: Number(e.target.value) })
              }
              className="px-3 py-2 text-sm border border-border rounded"
            />
            <select
              value={form.fuel_type}
              onChange={(e) => setForm({ ...form, fuel_type: e.target.value })}
              className="px-3 py-2 text-sm border border-border rounded"
            >
              <option value="diesel">Diesel</option>
              <option value="cng">CNG</option>
              <option value="electric">Electric</option>
              <option value="petrol">Petrol</option>
            </select>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <Button
              type="button"
              variant="secondary"
              onClick={() => setOpen(false)}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={createMutation.isPending}>
              Save Vehicle
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
