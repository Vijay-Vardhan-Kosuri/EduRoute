import React from "react";
import { useQuery } from "@tanstack/react-query";
import { staffApi } from "../../api/endpoints";
import {
  Card,
  LoadingState,
  PageHeader,
  StatusBadge,
} from "../../components/ui";

export const DriversPage: React.FC = () => {
  const { data, isLoading } = useQuery({
    queryKey: ["drivers"],
    queryFn: async () => (await staffApi.listDrivers()).data,
  });

  const { data: expiring } = useQuery({
    queryKey: ["drivers-expiring"],
    queryFn: async () => (await staffApi.expiringLicenses(30)).data,
  });

  return (
    <div>
      <PageHeader
        title="Drivers & Transport Staff"
        subtitle="Driver roster, license validity verification, and trip eligibility."
      />

      {expiring && expiring.length > 0 && (
        <div className="mb-4 px-3 py-2 bg-amber-50 border border-amber-100 rounded text-xs text-amber-700">
          <strong>License Expiry Alert:</strong> {expiring.length} driver(s)
          have licenses expiring within 30 days (
          {expiring.map((d) => d.full_name).join(", ")}).
        </div>
      )}

      <Card>
        {isLoading ? (
          <LoadingState />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-border text-muted uppercase">
                  <th className="py-2.5 px-2">Emp ID</th>
                  <th className="py-2.5 px-2">Driver</th>
                  <th className="py-2.5 px-2">License #</th>
                  <th className="py-2.5 px-2">Expiry</th>
                  <th className="py-2.5 px-2">Experience</th>
                  <th className="py-2.5 px-2">Rating</th>
                  <th className="py-2.5 px-2">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {data?.results.map((d) => (
                  <tr key={d.id} className="hover:bg-canvas/60">
                    <td className="py-2.5 px-2 font-mono">{d.employee_id}</td>
                    <td className="py-2.5 px-2 font-medium text-ink">
                      {d.full_name}
                    </td>
                    <td className="py-2.5 px-2 font-mono">
                      {d.license_number}
                    </td>
                    <td className="py-2.5 px-2">
                      <span
                        className={
                          d.is_license_valid
                            ? "text-ink"
                            : "text-red-600 font-semibold"
                        }
                      >
                        {d.license_expiry}
                      </span>
                    </td>
                    <td className="py-2.5 px-2">{d.experience_years} yrs</td>
                    <td className="py-2.5 px-2 tabular-nums">{d.rating}</td>
                    <td className="py-2.5 px-2">
                      <StatusBadge status={d.employment_status} />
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
