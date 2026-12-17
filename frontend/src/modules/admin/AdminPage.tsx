import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { adminApi } from "../../api/endpoints";
import {
  Card,
  LoadingState,
  PageHeader,
  StatusBadge,
} from "../../components/ui";

export const AdminPage: React.FC = () => {
  const [tab, setTab] = useState<"roles" | "users" | "audit">("roles");

  const { data: roles, isLoading: loadingRoles } = useQuery({
    queryKey: ["admin-roles"],
    queryFn: async () => (await adminApi.listRoles()).data,
  });
  const { data: users, isLoading: loadingUsers } = useQuery({
    queryKey: ["admin-users"],
    queryFn: async () => (await adminApi.listUsers()).data,
    enabled: tab === "users",
  });
  const { data: logs, isLoading: loadingLogs } = useQuery({
    queryKey: ["admin-audit"],
    queryFn: async () => (await adminApi.listAuditLogs()).data,
    enabled: tab === "audit",
  });

  return (
    <div>
      <PageHeader
        title="System Administration"
        subtitle="Manage RBAC roles, user accounts, and security audit logs."
      />

      <div className="flex gap-2 mb-4 border-b border-border pb-2">
        {(["roles", "users", "audit"] as const).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-3 py-1.5 rounded text-xs font-medium capitalize ${
              tab === t
                ? "bg-brand-500 text-white"
                : "bg-surface border border-border text-ink"
            }`}
          >
            {t === "roles"
              ? "RBAC Roles & Permissions"
              : t === "users"
                ? "Users"
                : "Audit Logs"}
          </button>
        ))}
      </div>

      {tab === "roles" && (
        <Card title="Configured RBAC Roles">
          {loadingRoles ? (
            <LoadingState />
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-border text-muted uppercase">
                    <th className="py-2 px-2">Level</th>
                    <th className="py-2 px-2">Role</th>
                    <th className="py-2 px-2">Code</th>
                    <th className="py-2 px-2">Permissions</th>
                    <th className="py-2 px-2">Description</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {roles?.results.map((r) => (
                    <tr key={r.id}>
                      <td className="py-2 px-2 font-mono">
                        {r.hierarchy_level}
                      </td>
                      <td className="py-2 px-2 font-medium text-ink">
                        {r.name}
                      </td>
                      <td className="py-2 px-2 font-mono text-muted">
                        {r.code}
                      </td>
                      <td className="py-2 px-2 tabular-nums">
                        {r.permission_count}
                      </td>
                      <td className="py-2 px-2 text-muted">{r.description}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      )}

      {tab === "users" && (
        <Card title="User Accounts">
          {loadingUsers ? (
            <LoadingState />
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-border text-muted uppercase">
                    <th className="py-2 px-2">Name</th>
                    <th className="py-2 px-2">Email</th>
                    <th className="py-2 px-2">Roles</th>
                    <th className="py-2 px-2">School</th>
                    <th className="py-2 px-2">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {users?.results.map((u) => (
                    <tr key={u.id}>
                      <td className="py-2 px-2 font-medium text-ink">
                        {u.full_name}
                      </td>
                      <td className="py-2 px-2">{u.email}</td>
                      <td className="py-2 px-2">{u.roles.join(", ")}</td>
                      <td className="py-2 px-2">
                        {u.school_name || "Platform"}
                      </td>
                      <td className="py-2 px-2">
                        <StatusBadge
                          status={u.is_active ? "active" : "inactive"}
                        />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      )}

      {tab === "audit" && (
        <Card title="Audit Trail">
          {loadingLogs ? (
            <LoadingState />
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-border text-muted uppercase">
                    <th className="py-2 px-2">Timestamp</th>
                    <th className="py-2 px-2">Actor</th>
                    <th className="py-2 px-2">Action</th>
                    <th className="py-2 px-2">Resource</th>
                    <th className="py-2 px-2">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {logs?.results.map((l) => (
                    <tr key={l.id}>
                      <td className="py-2 px-2 text-muted">
                        {new Date(l.created_at).toLocaleString()}
                      </td>
                      <td className="py-2 px-2">{l.actor_email || "System"}</td>
                      <td className="py-2 px-2 font-mono">{l.action}</td>
                      <td className="py-2 px-2">{l.resource_type}</td>
                      <td className="py-2 px-2 tabular-nums">
                        {l.status_code ?? "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      )}
    </div>
  );
};
