import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { supportApi } from "../../api/endpoints";
import {
  Button,
  Card,
  LoadingState,
  Modal,
  PageHeader,
  StatusBadge,
} from "../../components/ui";

export const SupportPage: React.FC = () => {
  const qc = useQueryClient();
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({
    subject: "",
    description: "",
    category: "route",
    priority: "medium",
  });

  const { data, isLoading } = useQuery({
    queryKey: ["support-tickets"],
    queryFn: async () => (await supportApi.list()).data,
  });

  const createMutation = useMutation({
    mutationFn: () => supportApi.create(form),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["support-tickets"] });
      setOpen(false);
      setForm({
        subject: "",
        description: "",
        category: "route",
        priority: "medium",
      });
    },
  });

  return (
    <div>
      <PageHeader
        title="Communication & Support"
        subtitle="Submit and track parent complaints, route requests, and transport inquiries."
        actions={
          <Button size="sm" onClick={() => setOpen(true)}>
            New Ticket
          </Button>
        }
      />

      <Card>
        {isLoading ? (
          <LoadingState />
        ) : (
          <div className="space-y-3">
            {data?.results.map((t) => (
              <div
                key={t.id}
                className="p-3 border border-border rounded bg-canvas/40"
              >
                <div className="flex items-center justify-between gap-2">
                  <div>
                    <span className="font-mono text-xs text-muted mr-2">
                      {t.ticket_number}
                    </span>
                    <span className="font-medium text-sm text-ink">
                      {t.subject}
                    </span>
                  </div>
                  <div className="flex gap-1.5">
                    <StatusBadge status={t.priority} />
                    <StatusBadge status={t.status} />
                  </div>
                </div>
                <p className="text-xs text-muted mt-1">{t.description}</p>
                <div className="text-[11px] text-muted mt-2">
                  By {t.created_by_name} · Category: {t.category}
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>

      <Modal
        open={open}
        title="Create Support Ticket"
        onClose={() => setOpen(false)}
      >
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMutation.mutate();
          }}
          className="space-y-3"
        >
          <input
            required
            placeholder="Subject"
            value={form.subject}
            onChange={(e) => setForm({ ...form, subject: e.target.value })}
            className="w-full px-3 py-2 text-sm border border-border rounded"
          />
          <div className="grid grid-cols-2 gap-3">
            <select
              value={form.category}
              onChange={(e) => setForm({ ...form, category: e.target.value })}
              className="px-3 py-2 text-sm border border-border rounded"
            >
              <option value="route">Route & Stop</option>
              <option value="delay">Bus Delay</option>
              <option value="driver">Driver / Staff</option>
              <option value="fee">Fees & Billing</option>
              <option value="safety">Safety Concern</option>
            </select>
            <select
              value={form.priority}
              onChange={(e) => setForm({ ...form, priority: e.target.value })}
              className="px-3 py-2 text-sm border border-border rounded"
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="urgent">Urgent</option>
            </select>
          </div>
          <textarea
            required
            rows={4}
            placeholder="Details..."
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
            <Button type="submit" disabled={createMutation.isPending}>
              Submit Ticket
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
