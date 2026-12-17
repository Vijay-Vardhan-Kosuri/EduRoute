import React, { useEffect, useRef } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import L from "leaflet";
import { RefreshCw } from "lucide-react";
import { trackingApi } from "../../api/endpoints";
import {
  Button,
  Card,
  LoadingState,
  PageHeader,
  StatusBadge,
} from "../../components/ui";
import { PermissionGate } from "../../permissions/rbac";

export const LiveTrackingPage: React.FC = () => {
  const queryClient = useQueryClient();
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);
  const markersRef = useRef<L.LayerGroup | null>(null);

  const { data, isLoading, refetch } = useQuery({
    queryKey: ["tracking-live"],
    queryFn: async () => (await trackingApi.live()).data,
    refetchInterval: 10000,
  });

  const simulateMutation = useMutation({
    mutationFn: () => trackingApi.simulateStep(),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["tracking-live"] });
    },
  });

  useEffect(() => {
    if (!mapContainerRef.current || mapInstanceRef.current) return;
    const map = L.map(mapContainerRef.current).setView([12.9682, 77.6408], 12);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
    }).addTo(map);
    markersRef.current = L.layerGroup().addTo(map);
    mapInstanceRef.current = map;
    return () => {
      map.remove();
      mapInstanceRef.current = null;
    };
  }, []);

  useEffect(() => {
    if (!mapInstanceRef.current || !markersRef.current || !data?.vehicles)
      return;
    markersRef.current.clearLayers();
    const bounds: Array<[number, number]> = [];
    data.vehicles.forEach((v) => {
      if (!v.location) return;
      const lat = parseFloat(v.location.latitude);
      const lng = parseFloat(v.location.longitude);
      if (Number.isNaN(lat) || Number.isNaN(lng)) return;
      bounds.push([lat, lng]);
      const color =
        v.tracking_status === "live"
          ? "#2d6a4f"
          : v.tracking_status === "stale"
            ? "#c87d28"
            : "#6b7280";
      const marker = L.circleMarker([lat, lng], {
        radius: 9,
        fillColor: color,
        color: "#ffffff",
        weight: 2,
        fillOpacity: 0.95,
      });
      marker.bindPopup(
        `<strong>${v.fleet_code}</strong> (${v.registration_number})<br/>` +
          `Status: ${v.tracking_status.toUpperCase()}<br/>` +
          `Speed: ${v.location.speed_kmh} km/h<br/>` +
          `Source: ${v.location.is_simulated ? "SIMULATED (Dev)" : "GPS Hardware"}`,
      );
      marker.addTo(markersRef.current!);
    });
    if (bounds.length > 0) {
      mapInstanceRef.current.fitBounds(bounds, {
        padding: [40, 40],
        maxZoom: 14,
      });
    }
  }, [data]);

  return (
    <div>
      <PageHeader
        title="Live GPS Fleet Tracking"
        subtitle="Simulated telemetry is clearly labeled when no physical GPS hardware is connected."
        actions={
          <>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => void refetch()}
            >
              <RefreshCw className="w-3.5 h-3.5" /> Refresh
            </Button>
            <PermissionGate permission="tracking.simulate">
              <Button
                size="sm"
                onClick={() => simulateMutation.mutate()}
                disabled={simulateMutation.isPending}
              >
                {simulateMutation.isPending
                  ? "Simulating..."
                  : "Simulate GPS Step"}
              </Button>
            </PermissionGate>
          </>
        }
      />

      <div className="mb-4 px-3 py-2 bg-amber-50 border border-amber-100 rounded text-xs text-amber-700">
        <strong>Telemetry Notice:</strong> Vehicles tagged{" "}
        <code>SIMULATED</code> use the local development GPS simulator. Stale
        threshold: {data?.stale_threshold_seconds ?? 120} seconds.
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <Card className="lg:col-span-2" title="OpenStreetMap Live View">
          <div
            ref={mapContainerRef}
            className="w-full h-[460px] rounded border border-border"
          />
        </Card>

        <Card title={`Fleet Feed (${data?.count ?? 0})`}>
          {isLoading ? (
            <LoadingState />
          ) : (
            <div className="space-y-3 max-h-[460px] overflow-y-auto">
              {(data?.vehicles || []).map((v) => (
                <div
                  key={v.vehicle_id}
                  className="p-3 rounded border border-border bg-canvas/50"
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-semibold text-sm text-ink">
                      {v.fleet_code}
                    </span>
                    <StatusBadge status={v.tracking_status} />
                  </div>
                  <div className="text-xs text-muted">
                    {v.registration_number}
                  </div>
                  {v.active_trip && (
                    <div className="text-xs text-ink mt-1">
                      Route: <strong>{v.active_trip.route_code}</strong> ·{" "}
                      {v.active_trip.driver_name}
                    </div>
                  )}
                  {v.location ? (
                    <div className="mt-2 pt-2 border-t border-border text-[11px] text-muted space-y-0.5">
                      <div>
                        Coords: {v.location.latitude}, {v.location.longitude}
                      </div>
                      <div>Speed: {v.location.speed_kmh} km/h</div>
                      <div>
                        Source:{" "}
                        <span
                          className={
                            v.location.is_simulated
                              ? "text-amber-700 font-medium"
                              : "text-brand-700"
                          }
                        >
                          {v.location.is_simulated
                            ? "SIMULATED (Dev)"
                            : "Hardware GPS"}
                        </span>
                      </div>
                    </div>
                  ) : (
                    <div className="mt-2 text-xs text-muted italic">
                      No GPS signal recorded yet.
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
};
