"use client";

import "leaflet/dist/leaflet.css";
import { useEffect, useMemo } from "react";
import L, { type LatLngBoundsExpression } from "leaflet";
import {
  CircleMarker,
  MapContainer,
  Marker,
  Polygon,
  Polyline,
  TileLayer,
  Tooltip,
  useMap,
  useMapEvents,
} from "react-leaflet";
import { healthColor } from "@/components/common/status-badges";
import type { LatLng } from "@/lib/geo/polygon";
import type { FarmMap, PcbNode } from "@/lib/api/types";

/** view: look around · edit/rectangle: draw the farm zone · place: click to put a new soil node */
export type DrawMode = "view" | "edit" | "rectangle" | "place";
export type BaseLayer = "satellite" | "plan";

const handleIcon = (index: number, active: boolean) =>
  L.divIcon({
    className: "",
    html: `<div class="zone-handle${active ? " zone-handle--active" : ""}">${index + 1}</div>`,
    iconSize: [26, 26],
    iconAnchor: [13, 13],
  });

const midIcon = L.divIcon({
  className: "",
  html: `<div class="zone-mid">+</div>`,
  iconSize: [18, 18],
  iconAnchor: [9, 9],
});

const nodeIcon = (label: string, status: string, selected: boolean) =>
  L.divIcon({
    className: "",
    html: `<div class="node-pin node-pin--${status}${selected ? " node-pin--selected" : ""}"><span>${label}</span></div>`,
    iconSize: [34, 34],
    iconAnchor: [17, 17],
  });

const newNodeIcon = L.divIcon({ className: "", html: `<div class="node-pin node-pin--new"><span>+</span></div>`, iconSize: [34, 34], iconAnchor: [17, 17] });

const shortCode = (code: string) => code.replace(/^[A-Za-z]+-?/, "").slice(0, 4) || code.slice(0, 4);

const meIcon = L.divIcon({ className: "", html: `<div class="me-pin"></div>`, iconSize: [18, 18], iconAnchor: [9, 9] });

function ClickCapture({
  mode,
  onClick,
  onCenter,
}: {
  mode: DrawMode;
  onClick: (p: LatLng) => void;
  onCenter: (p: LatLng) => void;
}) {
  const map = useMapEvents({
    click: (e) => {
      if (mode !== "view") onClick([e.latlng.lat, e.latlng.lng]);
    },
    moveend: () => {
      const c = map.getCenter();
      onCenter([c.lat, c.lng]);
    },
  });
  useEffect(() => {
    const c = map.getCenter();
    onCenter([c.lat, c.lng]);
    // report the initial centre once
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [map]);
  useEffect(() => {
    map.getContainer().style.cursor = mode === "view" ? "" : "crosshair";
    // double-click deletes a corner while editing, so it must not zoom
    if (mode === "view" || mode === "place") map.doubleClickZoom.enable();
    else map.doubleClickZoom.disable();
  }, [map, mode]);
  return null;
}

/** Fits the view once on load, then flies when asked (my position / farm centre). */
function ViewController({ fit, flyTo }: { fit: LatLng[]; flyTo: { point: LatLng; key: number } | null }) {
  const map = useMap();
  useEffect(() => {
    if (fit.length >= 2) map.fitBounds(fit as LatLngBoundsExpression, { padding: [40, 40], maxZoom: 18 });
    // fit once on mount only
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [map]);
  useEffect(() => {
    if (flyTo) map.flyTo(flyTo.point, Math.max(map.getZoom(), 17), { duration: 0.8 });
  }, [map, flyTo]);
  return null;
}

export default function ZoneMap({
  data,
  points,
  mode,
  rectStart,
  baseLayer,
  me,
  flyTo,
  nodes = [],
  selectedNodeId = null,
  pendingNode = null,
  onSelectNode,
  onMoveNode,
  onMapClick,
  onMovePoint,
  onInsertPoint,
  onRemovePoint,
  onCenter,
}: {
  data: FarmMap;
  points: LatLng[];
  mode: DrawMode;
  rectStart: LatLng | null;
  baseLayer: BaseLayer;
  me: LatLng | null;
  flyTo: { point: LatLng; key: number } | null;
  nodes?: PcbNode[];
  selectedNodeId?: string | null;
  pendingNode?: LatLng | null;
  onSelectNode?: (id: string) => void;
  onMoveNode?: (id: string, p: LatLng) => void;
  onMapClick: (p: LatLng) => void;
  onMovePoint: (index: number, p: LatLng) => void;
  onInsertPoint: (afterIndex: number, p: LatLng) => void;
  onRemovePoint: (index: number) => void;
  onCenter: (p: LatLng) => void;
}) {
  const initialFit = useMemo<LatLng[]>(() => {
    const b = data.farm.boundary_polygon as LatLng[];
    return b.length >= 3 ? b : data.trees.map((t) => [t.latitude, t.longitude] as LatLng);
    // computed once for the first fit
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const editing = mode === "edit" || mode === "rectangle";
  const selected = nodes.find((n) => n.id === selectedNodeId);
  const zoneStyle = editing
    ? { color: "#F2C14E", weight: 3, dashArray: "8 6", fillColor: "#F2C14E", fillOpacity: 0.15 }
    : { color: "#F2C14E", weight: 3, fillColor: "#6D984B", fillOpacity: 0.18 };

  return (
    <MapContainer
      center={[data.farm.latitude, data.farm.longitude]}
      zoom={17}
      maxZoom={20}
      scrollWheelZoom
      className="h-full w-full"
    >
      {baseLayer === "satellite" ? (
        <TileLayer
          attribution="Imagery &copy; Esri, Maxar, Earthstar Geographics"
          url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
          maxZoom={20}
          maxNativeZoom={19}
        />
      ) : (
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          maxZoom={20}
          maxNativeZoom={19}
        />
      )}
      <ViewController fit={initialFit} flyTo={flyTo} />
      <ClickCapture mode={mode} onClick={onMapClick} onCenter={onCenter} />

      {/* Trees as small dots for orientation */}
      {data.trees.map((t) => (
        <CircleMarker
          key={t.id}
          center={[t.latitude, t.longitude]}
          radius={4}
          interactive={!editing}
          pathOptions={{ color: "#fff", weight: 1, fillColor: healthColor[t.health_status], fillOpacity: 0.95 }}
        >
          {!editing && <Tooltip>{t.tree_code}</Tooltip>}
        </CircleMarker>
      ))}

      {points.length >= 3 && <Polygon positions={points} pathOptions={zoneStyle} interactive={false} />}
      {points.length === 2 && <Polyline positions={points} pathOptions={{ color: "#F2C14E", weight: 3, dashArray: "8 6" }} />}

      {rectStart && (
        <CircleMarker center={rectStart} radius={7} pathOptions={{ color: "#fff", weight: 2, fillColor: "#F2C14E", fillOpacity: 1 }} />
      )}

      {/* Corner handles: drag to move, double-click to delete */}
      {editing &&
        points.map((p, i) => (
          <Marker
            key={`c-${i}-${p[0]}-${p[1]}`}
            position={p}
            draggable
            icon={handleIcon(i, i === points.length - 1)}
            eventHandlers={{
              dragend: (e) => {
                const ll = (e.target as L.Marker).getLatLng();
                onMovePoint(i, [ll.lat, ll.lng]);
              },
              dblclick: (e) => {
                L.DomEvent.stop(e);
                onRemovePoint(i);
              },
            }}
          />
        ))}

      {/* "+" handles in the middle of each side: drag or click to add a corner there */}
      {mode === "edit" &&
        points.length >= 3 &&
        points.map((p, i) => {
          const q = points[(i + 1) % points.length];
          const mid: LatLng = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
          return (
            <Marker
              key={`m-${i}-${mid[0]}-${mid[1]}`}
              position={mid}
              draggable
              icon={midIcon}
              eventHandlers={{
                click: (e) => {
                  L.DomEvent.stop(e);
                  onInsertPoint(i, mid);
                },
                dragend: (e) => {
                  const ll = (e.target as L.Marker).getLatLng();
                  onInsertPoint(i, [ll.lat, ll.lng]);
                },
              }}
            />
          );
        })}

      {/* Links from the selected node to its 4 trees */}
      {selected &&
        selected.trees.map((t) => (
          <Polyline
            key={`l-${t.id}`}
            positions={[[selected.latitude, selected.longitude], [t.latitude, t.longitude]]}
            pathOptions={{ color: "#ffffff", weight: 2, dashArray: "4 4", opacity: 0.9 }}
            interactive={false}
          />
        ))}

      {/* Soil PCB nodes: colour = status; the selected one can be dragged to move it */}
      {!editing &&
        nodes.map((n) => (
          <Marker
            key={`${n.id}-${n.latitude}-${n.longitude}-${n.status}-${n.id === selectedNodeId}`}
            position={[n.latitude, n.longitude]}
            icon={nodeIcon(shortCode(n.node_code), n.status, n.id === selectedNodeId)}
            draggable={mode === "view" && n.id === selectedNodeId && !!onMoveNode}
            zIndexOffset={n.id === selectedNodeId ? 1000 : n.status === "critical" ? 500 : 0}
            eventHandlers={{
              click: (e) => {
                L.DomEvent.stop(e);
                onSelectNode?.(n.id);
              },
              dragend: (e) => {
                const ll = (e.target as L.Marker).getLatLng();
                onMoveNode?.(n.id, [ll.lat, ll.lng]);
              },
            }}
          >
            <Tooltip direction="top" offset={[0, -14]}>
              {n.node_code}
            </Tooltip>
          </Marker>
        ))}

      {pendingNode && <Marker position={pendingNode} icon={newNodeIcon} />}

      {me && <Marker position={me} icon={meIcon} />}
    </MapContainer>
  );
}
