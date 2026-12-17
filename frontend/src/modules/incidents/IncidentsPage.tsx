import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { AlertTriangle } from "lucide-react";
import { incidentsApi } from "../../api/endpoints";
import {
  Button,
  Card,
  LoadingState,
  Modal,
  PageHeader,
  StatusBadge,
} from "../../components/ui";
import { PermissionGate } from "../../permissions/rbac";

export const IncidentsPage: React.FC = () => {
  const qc = useQueryClient();
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState<{
    incident_type: string;
    severity: "low" | "medium" | "high" | "critical";
    title: string;
    description: string;
  }>({
    incident_type: "breakdown",
    severity: "high",
    title: "",
    description: "",
  });

  const { data, isLoading } = useQuery({
    queryKey: ["incidents"],
    queryFn: async () => (await incidentsApi.list()).data,
  });

  const createMutation = useMutation({
    mutationFn: () => incidentsApi.create(form),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["incidents"] });
      setOpen(false);
      setForm({
        incident_type: "breakdown",
        severity: "high",
        title: "",
        description: "",
      });
    },
  });

  const resolveMutation = useMutation({
    mutationFn: (id: string) =>
      incidentsApi.resolve(id, "Resolved by operations team."),
    onSuccess: () => void qc.invalidateQueries({ queryKey: ["incidents"] }),
  });

  return (
    <div>
      <PageHeader
        title="Emergency & Incident Management"
        subtitle="Track breakdowns, delays, and safety alerts with responder workflows."
        actions={
          <PermissionGate permission="incidents.report">
            <Button variant="danger" size="sm" onClick={() => setOpen(true)}>
              <AlertTriangle className="w-4 h-4" /> Report Incident
            </Button>
          </PermissionGate>
        }
      />

      <Card>
        {isLoading ? (
          <LoadingState />
        ) : (
          <div className="space-y-3">
            {data?.results.map((inc) => (
              <div
                key={inc.id}
                className="p-4 border border-border rounded bg-canvas/40"
              >
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-1">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs text-muted">
                      {inc.incident_code}
                    </span>
                    <span className="font-semibold text-sm text-ink">
                      {inc.title}
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <StatusBadge status={inc.severity} />
                    <StatusBadge status={inc.status} />
                  </div>
                </div>
                <p className="text-xs text-muted mb-2">{inc.description}</p>
                <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] text-muted">
                  <span>
                    Type: {inc.incident_type} · Vehicle:{" "}
                    {inc.vehicle_code || "—"} · Route: {inc.route_code || "—"} ·
                    Reported by: {inc.reported_by_name || "—"}
                  </span>
                  <PermissionGate permission="incidents.manage">
                    {inc.status !== "resolved" && inc.status !== "closed" && (
                      <Button
                        size="sm"
                        variant="secondary"
                        onClick={() => resolveMutation.mutate(inc.id)}
                      >
                        Mark Resolved
                      </Button>
                    )}
                  </PermissionGate>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>

      <Modal
        open={open}
        title="Report Incident / Emergency"
        onClose={() => setOpen(false)}
      >
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMutation.mutate();
          }}
          className="space-y-3"
        >
          <div className="grid grid-cols-2 gap-3">
            <select
              value={form.incident_type}
              onChange={(e) =>
                setForm({ ...form, incident_type: e.target.value })
              }
              className="px-3 py-2 text-sm border border-border rounded"
            >
              <option value="breakdown">Vehicle Breakdown</option>
              <option value="delay">Severe Delay</option>
              <option value="safety">Student Safety</option>
              <option value="accident">Accident</option>
              <option value="medical">Medical Emergency</option>
            </select>
            <select
              value={form.severity}
              onChange={(e) =>
                setForm({
                  ...form,
                  severity: e.target.value as
                    "low" | "medium" | "high" | "critical",
                })
              }
              className="px-3 py-2 text-sm border border-border rounded"
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="critical">Critical</option>
            </select>
          </div>
          <input
            required
            placeholder="Incident title"
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
            className="w-full px-3 py-2 text-sm border border-border rounded"
          />
          <textarea
            required
            rows={4}
            placeholder="Describe the incident and location..."
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            className="w-full px-3 py-2 text-sm border border-border rounded"
          />
          <div className="flex justify-end gap-2">
            <Button
              type="button"
              variant="secondary"
              onClick={() => setOpen(false)}
            >
              Cancel
            </Button>
            <Button
              type="submit"
              variant="danger"
              disabled={createMutation.isPending}
            >
              Submit Report
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
