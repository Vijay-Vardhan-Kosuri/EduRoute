import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { attendanceApi, studentsApi, tripsApi } from "../../api/endpoints";
import {
  Button,
  Card,
  LoadingState,
  PageHeader,
  StatusBadge,
} from "../../components/ui";
import { PermissionGate } from "../../permissions/rbac";

export const AttendancePage: React.FC = () => {
  const qc = useQueryClient();
  const [selectedTrip, setSelectedTrip] = useState("");

  const { data: trips } = useQuery({
    queryKey: ["trips"],
    queryFn: async () => (await tripsApi.list()).data,
  });
  const { data: students } = useQuery({
    queryKey: ["students"],
    queryFn: async () => (await studentsApi.list()).data,
  });
  const { data: records, isLoading } = useQuery({
    queryKey: ["attendance", selectedTrip],
    queryFn: async () =>
      (
        await attendanceApi.list(
          selectedTrip ? { trip: selectedTrip } : undefined,
        )
      ).data,
  });

  const markMutation = useMutation({
    mutationFn: (payload: {
      trip: string;
      student: string;
      status: "boarded" | "dropped_off" | "absent";
    }) => attendanceApi.mark(payload),
    onSuccess: () => void qc.invalidateQueries({ queryKey: ["attendance"] }),
  });

  const activeTripId = selectedTrip || trips?.results?.[0]?.id || "";

  return (
    <div>
      <PageHeader
        title="Boarding & Drop-Off Attendance"
        subtitle="Record student transport attendance and trigger parent notifications."
      />

      <PermissionGate permission="attendance.mark">
        <Card className="mb-4" title="Quick Attendance Marking">
          <div className="mb-3">
            <label className="block text-xs text-muted mb-1">Active Trip</label>
            <select
              value={activeTripId}
              onChange={(e) => setSelectedTrip(e.target.value)}
              className="w-full sm:w-96 px-3 py-2 text-sm border border-border rounded"
            >
              {trips?.results.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.trip_code} ({t.route_code} — {t.status})
                </option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
            {(students?.results || []).slice(0, 6).map((st) => (
              <div
                key={st.id}
                className="p-3 border border-border rounded bg-canvas/40 flex flex-col gap-2"
              >
                <div>
                  <div className="text-sm font-medium text-ink">
                    {st.full_name}
                  </div>
                  <div className="text-xs text-muted">
                    {st.admission_number} · {st.class_name}
                  </div>
                </div>
                <div className="flex gap-1.5">
                  <Button
                    size="sm"
                    disabled={!activeTripId || markMutation.isPending}
                    onClick={() =>
                      markMutation.mutate({
                        trip: activeTripId,
                        student: st.id,
                        status: "boarded",
                      })
                    }
                  >
                    Boarded
                  </Button>
                  <Button
                    size="sm"
                    variant="secondary"
                    disabled={!activeTripId || markMutation.isPending}
                    onClick={() =>
                      markMutation.mutate({
                        trip: activeTripId,
                        student: st.id,
                        status: "dropped_off",
                      })
                    }
                  >
                    Dropped Off
                  </Button>
                  <Button
                    size="sm"
                    variant="ghost"
                    disabled={!activeTripId || markMutation.isPending}
                    onClick={() =>
                      markMutation.mutate({
                        trip: activeTripId,
                        student: st.id,
                        status: "absent",
                      })
                    }
                  >
                    Absent
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </PermissionGate>

      <Card title="Recorded Attendance Log">
        {isLoading ? (
          <LoadingState />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-border text-muted uppercase">
                  <th className="py-2.5 px-2">Student</th>
                  <th className="py-2.5 px-2">Trip</th>
                  <th className="py-2.5 px-2">Route</th>
                  <th className="py-2.5 px-2">Status</th>
                  <th className="py-2.5 px-2">Recorded At</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {records?.results.map((r) => (
                  <tr key={r.id}>
                    <td className="py-2.5 px-2 font-medium text-ink">
                      {r.student_name}{" "}
                      <span className="text-muted">({r.admission_number})</span>
                    </td>
                    <td className="py-2.5 px-2 font-mono">{r.trip_code}</td>
                    <td className="py-2.5 px-2">{r.route_code}</td>
                    <td className="py-2.5 px-2">
                      <StatusBadge status={r.status} />
                    </td>
                    <td className="py-2.5 px-2 text-muted">
                      {new Date(r.recorded_at).toLocaleString()}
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
