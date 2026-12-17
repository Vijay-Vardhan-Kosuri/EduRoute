import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus } from "lucide-react";
import { studentsApi } from "../../api/endpoints";
import { extractErrorMessage } from "../../api/client";
import {
  Button,
  Card,
  EmptyState,
  LoadingState,
  Modal,
  PageHeader,
  StatusBadge,
} from "../../components/ui";
import { PermissionGate } from "../../permissions/rbac";

export const StudentsPage: React.FC = () => {
  const qc = useQueryClient();
  const [search, setSearch] = useState("");
  const [open, setOpen] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    admission_number: "",
    first_name: "",
    last_name: "",
    class_name: "Grade 5",
    section: "A",
    pickup_address: "",
    emergency_contact_phone: "",
  });

  const { data, isLoading } = useQuery({
    queryKey: ["students", search],
    queryFn: async () =>
      (await studentsApi.list(search ? { search } : undefined)).data,
  });

  const createMutation = useMutation({
    mutationFn: () => studentsApi.create(form),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["students"] });
      setOpen(false);
      setForm({
        admission_number: "",
        first_name: "",
        last_name: "",
        class_name: "Grade 5",
        section: "A",
        pickup_address: "",
        emergency_contact_phone: "",
      });
    },
    onError: (err) => setError(extractErrorMessage(err)),
  });

  return (
    <div>
      <PageHeader
        title="Students"
        subtitle="Manage student transport profiles, route allocations, and guardian contacts."
        actions={
          <PermissionGate permission="students.manage">
            <Button size="sm" onClick={() => setOpen(true)}>
              <Plus className="w-4 h-4" /> Register Student
            </Button>
          </PermissionGate>
        }
      />

      <Card>
        <div className="mb-4 flex flex-col sm:flex-row gap-3 justify-between">
          <input
            type="search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by admission no, name, or class..."
            className="w-full sm:w-80 px-3 py-1.5 text-sm border border-border rounded"
          />
          <span className="text-xs text-muted self-center">
            {data?.count ?? 0} students
          </span>
        </div>

        {isLoading ? (
          <LoadingState />
        ) : (data?.results || []).length === 0 ? (
          <EmptyState
            title="No students found"
            description="Register a student or adjust your search."
          />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-border text-muted uppercase">
                  <th className="py-2.5 px-2">Admission #</th>
                  <th className="py-2.5 px-2">Student</th>
                  <th className="py-2.5 px-2">Class</th>
                  <th className="py-2.5 px-2">Route / Stop</th>
                  <th className="py-2.5 px-2">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {data?.results.map((s) => (
                  <tr key={s.id} className="hover:bg-canvas/60">
                    <td className="py-2.5 px-2 font-mono">
                      {s.admission_number}
                    </td>
                    <td className="py-2.5 px-2 font-medium text-ink">
                      {s.full_name}
                    </td>
                    <td className="py-2.5 px-2">
                      {s.class_name} {s.section}
                    </td>
                    <td className="py-2.5 px-2">
                      {s.active_allocation ? (
                        <span>
                          <strong>{s.active_allocation.route_code}</strong> ·{" "}
                          {s.active_allocation.pickup_stop_name || "No stop"}
                        </span>
                      ) : (
                        <span className="text-muted">Unassigned</span>
                      )}
                    </td>
                    <td className="py-2.5 px-2">
                      <StatusBadge status={s.transport_status} />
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
        title="Register Student"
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
          <input
            required
            placeholder="Admission Number (e.g. OIS-2026-099)"
            value={form.admission_number}
            onChange={(e) =>
              setForm({ ...form, admission_number: e.target.value })
            }
            className="w-full px-3 py-2 text-sm border border-border rounded"
          />
          <div className="grid grid-cols-2 gap-3">
            <input
              required
              placeholder="First Name"
              value={form.first_name}
              onChange={(e) => setForm({ ...form, first_name: e.target.value })}
              className="px-3 py-2 text-sm border border-border rounded"
            />
            <input
              required
              placeholder="Last Name"
              value={form.last_name}
              onChange={(e) => setForm({ ...form, last_name: e.target.value })}
              className="px-3 py-2 text-sm border border-border rounded"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <input
              required
              placeholder="Class"
              value={form.class_name}
              onChange={(e) => setForm({ ...form, class_name: e.target.value })}
              className="px-3 py-2 text-sm border border-border rounded"
            />
            <input
              placeholder="Section"
              value={form.section}
              onChange={(e) => setForm({ ...form, section: e.target.value })}
              className="px-3 py-2 text-sm border border-border rounded"
            />
          </div>
          <input
            placeholder="Pickup Address"
            value={form.pickup_address}
            onChange={(e) =>
              setForm({ ...form, pickup_address: e.target.value })
            }
            className="w-full px-3 py-2 text-sm border border-border rounded"
          />
          <input
            placeholder="Emergency Contact Phone"
            value={form.emergency_contact_phone}
            onChange={(e) =>
              setForm({ ...form, emergency_contact_phone: e.target.value })
            }
            className="w-full px-3 py-2 text-sm border border-border rounded"
          />
          <div className="flex justify-end gap-2 pt-2">
            <Button
              type="button"
              variant="secondary"
              onClick={() => setOpen(false)}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={createMutation.isPending}>
              {createMutation.isPending ? "Saving..." : "Save Student"}
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
