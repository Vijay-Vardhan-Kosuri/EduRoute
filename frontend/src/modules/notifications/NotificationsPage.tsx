import React from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { notificationsApi } from "../../api/endpoints";
import {
  Button,
  Card,
  EmptyState,
  LoadingState,
  PageHeader,
  StatusBadge,
} from "../../components/ui";

export const NotificationsPage: React.FC = () => {
  const qc = useQueryClient();
  const { data, isLoading } = useQuery({
    queryKey: ["notifications"],
    queryFn: async () => (await notificationsApi.list()).data,
  });

  const markAllMutation = useMutation({
    mutationFn: () => notificationsApi.markAllRead(),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["notifications"] });
      void qc.invalidateQueries({ queryKey: ["notifications-unread"] });
    },
  });

  return (
    <div>
      <PageHeader
        title="Notifications"
        subtitle="Boarding alerts, delay updates, fee reminders, and emergency broadcasts."
        actions={
          <Button
            variant="secondary"
            size="sm"
            onClick={() => markAllMutation.mutate()}
          >
            Mark all as read
          </Button>
        }
      />
      <Card>
        {isLoading ? (
          <LoadingState />
        ) : (data?.results || []).length === 0 ? (
          <EmptyState title="No notifications yet" />
        ) : (
          <div className="divide-y divide-border">
            {data?.results.map((n) => (
              <div
                key={n.id}
                className={`py-3 px-2 ${n.is_read ? "opacity-70" : "bg-brand-50/40"}`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium text-sm text-ink">
                    {n.title}
                  </span>
                  <div className="flex items-center gap-2">
                    <StatusBadge status={n.channel} />
                    <span className="text-[11px] text-muted">
                      {new Date(n.created_at).toLocaleString()}
                    </span>
                  </div>
                </div>
                <p className="text-xs text-muted mt-1">{n.message}</p>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
};
