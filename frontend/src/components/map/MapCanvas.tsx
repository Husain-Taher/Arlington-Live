"use client";

import React, { useEffect, useRef, useState, useCallback } from "react";
import maplibregl from "maplibre-gl";
import { useNavigationStore } from "@/store/navigationStore";
import { ARLINGTON_COORDS, MAP_STYLES, MapLayoutMode } from "@/lib/constants";
import {
  fetchSignals,
  fetchRoutes,
  fetchBuildings,
  fetchBuildingsGeoJSON,
  LiveDataEnvelope,
  BuildingValue
} from "@/lib/api";

const getStyleDefinition = (layout: MapLayoutMode): any => {
  switch (layout) {
    case "satellite":
      return MAP_STYLES.satellite;
    case "scenic":
      return MAP_STYLES.vectorLiberty;
    case "daylight":
      return MAP_STYLES.vectorPositron;
    case "obsidian":
    default:
      return MAP_STYLES.vectorDark;
  }
};

export const MapCanvas: React.FC = () => {
  const mapContainer = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const signalMarkersRef = useRef<maplibregl.Marker[]>([]);
  const landmarkMarkersRef = useRef<maplibregl.Marker[]>([]);
  const destinationMarkerRef = useRef<maplibregl.Marker | null>(null);
  const userMarkerRef = useRef<maplibregl.Marker | null>(null);
  const altLayerIdsRef = useRef<string[]>([]);
  const buildingsDataRef = useRef<LiveDataEnvelope<BuildingValue>[]>([]);
  const buildingsGeoJSONRef = useRef<any>(null);

  const {
    userLocation,
    heading,
    origin,
    destination,
    routes,
    setRoutes,
    activeRouteIndex,
    setActiveRouteIndex,
    selectedProfile,
    isNavigating,
    currentStepIndex,
    signals,
    setSignals,
    buildings,
    setBuildings,
    setSelectedBuilding,
    mapLayout,
    layers,
  } = useNavigationStore();

  const [mapLoaded, setMapLoaded] = useState(false);
  const [styleVersion, setStyleVersion] = useState(0);

  // Setup / update 3D Architectural Digital Twin layer
  const setupBuildingsLayer = useCallback((map: maplibregl.Map, geojson: any, layout: MapLayoutMode) => {
    if (!geojson) return;
    const sourceId = "source-arlington-3d-buildings";
    const layerId = "layer-3d-buildings-extrusion";

    try {
      if (map.getSource(sourceId)) {
        (map.getSource(sourceId) as maplibregl.GeoJSONSource).setData(geojson);
      } else {
        map.addSource(sourceId, {
          type: "geojson",
          data: geojson
        });
      }

      const isSat = layout === "satellite";

      if (!map.getLayer(layerId)) {
        // Architectural Semi-Translucent Glass Twin (never solid opaque block)
        map.addLayer({
          id: layerId,
          type: "fill-extrusion",
          source: sourceId,
          layout: {
            visibility: layers.buildings3d ? "visible" : "none"
          },
          paint: {
            "fill-extrusion-color": isSat
              ? [
                  "interpolate",
                  ["linear"],
                  ["get", "height_meters"],
                  0, "#38bdf8",
                  20, "#0284c7",
                  45, "#0369a1",
                  90, "#075985"
                ]
              : [
                  "interpolate",
                  ["linear"],
                  ["get", "height_meters"],
                  0, "#334155",
                  20, "#475569",
                  45, "#64748b",
                  90, "#94a3b8"
                ],
            "fill-extrusion-height": ["get", "height_meters"],
            "fill-extrusion-base": ["get", "min_height_meters"],
            "fill-extrusion-opacity": isSat ? 0.48 : 0.65
          }
        });

        // Click on 3D geometry opens venue details
        map.on("click", layerId, (e) => {
          if (e.features && e.features.length > 0) {
            const feat = e.features[0];
            const bldId = feat.properties?.id;
            const match = buildingsDataRef.current.find((b) => b.entity_id === bldId);
            if (match) {
              setSelectedBuilding(match);
            }
          }
        });

        map.on("mouseenter", layerId, () => {
          map.getCanvas().style.cursor = "pointer";
        });

        map.on("mouseleave", layerId, () => {
          map.getCanvas().style.cursor = "";
        });
      } else {
        map.setLayoutProperty(
          layerId,
          "visibility",
          layers.buildings3d ? "visible" : "none"
        );
        map.setPaintProperty(
          layerId,
          "fill-extrusion-opacity",
          isSat ? 0.48 : 0.65
        );
      }
    } catch (err) {
      console.warn("Failed to configure 3D buildings extrusion:", err);
    }
  }, [layers.buildings3d, setSelectedBuilding]);

  // Initialize MapLibre GL Map with selected basemap layout
  useEffect(() => {
    if (!mapContainer.current || mapRef.current) return;

    const searchParams = typeof window !== "undefined" ? new URLSearchParams(window.location.search) : null;
    const initialLng = searchParams?.get("lng") ? parseFloat(searchParams.get("lng")!) : ARLINGTON_COORDS.lng;
    const initialLat = searchParams?.get("lat") ? parseFloat(searchParams.get("lat")!) : ARLINGTON_COORDS.lat;
    const initialZoom = searchParams?.get("zoom") ? parseFloat(searchParams.get("zoom")!) : ARLINGTON_COORDS.zoom;
    const initialPitch = searchParams?.get("pitch") ? parseFloat(searchParams.get("pitch")!) : 45;
    const initialLayoutParam = searchParams?.get("layout");
    const activeLayout = (initialLayoutParam && ["satellite", "scenic", "obsidian", "daylight"].includes(initialLayoutParam))
      ? (initialLayoutParam as MapLayoutMode)
      : mapLayout;

    const initialStyle = getStyleDefinition(activeLayout);

    const map = new maplibregl.Map({
      container: mapContainer.current,
      style: initialStyle,
      center: [initialLng, initialLat],
      zoom: initialZoom,
      pitch: initialPitch,
      bearing: 0,
      attributionControl: false,
    });

    map.addControl(new maplibregl.NavigationControl({ showCompass: true }), "bottom-right");
    map.addControl(
      new maplibregl.AttributionControl({
        compact: true,
        customAttribution: "Arlington Live • Esri World Imagery • City of Arlington Open Data • OpenStreetMap",
      }),
      "bottom-left"
    );

    map.on("load", () => {
      setMapLoaded(true);
      mapRef.current = map;
    });

    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, []);

  // Handle Basemap Layout Switch (Satellite Orthophoto, Scenic, Night, Daylight)
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapLoaded) return;

    const newStyle = getStyleDefinition(mapLayout);
    map.setStyle(newStyle);

    const handleStyleLoad = () => {
      // Re-add 3D buildings after basemap style switch
      if (buildingsGeoJSONRef.current) {
        setupBuildingsLayer(map, buildingsGeoJSONRef.current, mapLayout);
      }
      // Increment styleVersion to trigger route re-draw
      setStyleVersion((v) => v + 1);
    };

    map.once("style.load", handleStyleLoad);
  }, [mapLayout, mapLoaded, setupBuildingsLayer]);

  // Fetch initial live signals, routes, and 3D buildings from backend APIs
  useEffect(() => {
    const initData = async () => {
      try {
        const [liveSignals, liveRoutes, liveBuildings, buildingsGeoJSON] = await Promise.all([
          fetchSignals(),
          fetchRoutes(origin, destination || [-97.0928, 32.7473], selectedProfile),
          fetchBuildings(),
          fetchBuildingsGeoJSON()
        ]);

        setSignals(liveSignals);
        setRoutes(liveRoutes);
        setBuildings(liveBuildings);
        buildingsDataRef.current = liveBuildings;
        buildingsGeoJSONRef.current = buildingsGeoJSON;

        const map = mapRef.current;
        if (map && map.isStyleLoaded()) {
          setupBuildingsLayer(map, buildingsGeoJSON, mapLayout);
        }
      } catch (err) {
        console.error("Error fetching live data from API Gateway:", err);
      }
    };

    if (mapLoaded) {
      initData();
    }
  }, [mapLoaded, origin, destination, selectedProfile, mapLayout, setSignals, setRoutes, setBuildings, setupBuildingsLayer]);

  // Toggle 3D Buildings Visibility when user clicks toggle
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapLoaded || !map.getLayer("layer-3d-buildings-extrusion")) return;
    map.setLayoutProperty(
      "layer-3d-buildings-extrusion",
      "visibility",
      layers.buildings3d ? "visible" : "none"
    );
  }, [layers.buildings3d, mapLoaded]);

  // Render Interactive 3D Landmark Beacon Badges
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapLoaded) return;

    landmarkMarkersRef.current.forEach((m) => m.remove());
    landmarkMarkersRef.current = [];

    if (!layers.buildings3d || !buildings || buildings.length === 0) return;

    buildings.forEach((bldEnv) => {
      const bld = bldEnv.value;
      const center = bld.center_coord || bldEnv.geometry?.coordinates?.[0]?.[0];
      if (!center || center.length < 2) return;

      const el = document.createElement("div");
      el.className = "cursor-pointer group flex flex-col items-center select-none transition-transform transform hover:scale-110 active:scale-95";
      el.innerHTML = `
        <div class="px-2.5 py-1 rounded-xl bg-[#090d16]/95 border border-slate-700/80 text-[11px] font-bold text-slate-200 shadow-2xl flex items-center gap-1.5 backdrop-blur-md transition-all group-hover:border-emerald-400 group-hover:bg-[#090d16]">
          <span class="text-sm leading-none">${bld.icon || "🏛️"}</span>
          <span class="max-w-[120px] truncate">${bld.name}</span>
        </div>
        <div class="w-2 h-2 rotate-45 bg-[#090d16] border-r border-b border-slate-700 -mt-1 group-hover:border-emerald-400"></div>
      `;

      el.addEventListener("click", (e) => {
        e.stopPropagation();
        setSelectedBuilding(bldEnv);
        map.easeTo({
          center: [center[0], center[1]],
          zoom: 16.2,
          pitch: 52,
          duration: 1000
        });
      });

      const marker = new maplibregl.Marker({ element: el, anchor: "bottom" })
        .setLngLat([center[0], center[1]])
        .addTo(map);

      landmarkMarkersRef.current.push(marker);
    });
  }, [buildings, layers.buildings3d, mapLoaded, setSelectedBuilding]);

  // Render Routes (Active Primary in Scenic Emerald + Alternatives in Slate)
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapLoaded || !map.isStyleLoaded()) return;

    // Clean up previous alternative layers & sources
    altLayerIdsRef.current.forEach((id) => {
      if (map.getLayer(id)) map.removeLayer(id);
      const sourceId = id.replace("layer-", "source-");
      if (map.getSource(sourceId)) map.removeSource(sourceId);
    });
    altLayerIdsRef.current = [];

    if (!routes || routes.length === 0) return;

    // 1. Render Alternative Routes first
    routes.forEach((routeEnvelope, idx) => {
      if (idx === activeRouteIndex) return;
      const altRoute = routeEnvelope.value;
      if (!altRoute?.geometry) return;

      const sourceId = `source-alt-route-${idx}`;
      const casingId = `layer-alt-casing-${idx}`;
      const lineId = `layer-alt-route-${idx}`;

      if (map.getSource(sourceId)) {
        (map.getSource(sourceId) as maplibregl.GeoJSONSource).setData(altRoute.geometry);
      } else {
        map.addSource(sourceId, {
          type: "geojson",
          data: altRoute.geometry,
        });

        map.addLayer({
          id: casingId,
          type: "line",
          source: sourceId,
          layout: { "line-join": "round", "line-cap": "round" },
          paint: {
            "line-color": "#090d16",
            "line-width": 6,
            "line-opacity": 0.8,
          },
        });

        map.addLayer({
          id: lineId,
          type: "line",
          source: sourceId,
          layout: { "line-join": "round", "line-cap": "round" },
          paint: {
            "line-color": "#64748b",
            "line-width": 4,
            "line-opacity": 0.85,
          },
        });

        map.on("click", lineId, () => {
          setActiveRouteIndex(idx);
        });
        map.on("mouseenter", lineId, () => {
          map.getCanvas().style.cursor = "pointer";
        });
        map.on("mouseleave", lineId, () => {
          map.getCanvas().style.cursor = "";
        });

        altLayerIdsRef.current.push(casingId, lineId);
      }
    });

    // 2. Render Primary Active Route on top
    const activeEnvelope = routes[activeRouteIndex];
    const activeRoute = activeEnvelope?.value;
    if (!activeRoute?.geometry) return;

    const activeSourceId = "source-active-route";
    const casingLayerId = "layer-active-casing";
    const coreLayerId = "layer-active-core";

    if (map.getSource(activeSourceId)) {
      (map.getSource(activeSourceId) as maplibregl.GeoJSONSource).setData(activeRoute.geometry);
    } else {
      map.addSource(activeSourceId, {
        type: "geojson",
        data: activeRoute.geometry,
      });

      map.addLayer({
        id: casingLayerId,
        type: "line",
        source: activeSourceId,
        layout: { "line-join": "round", "line-cap": "round" },
        paint: {
          "line-color": "#064e3b",
          "line-width": 8.5,
          "line-opacity": 0.9,
        },
      });

      // Alpine Mint active route line (calm, scenic, high-legibility)
      map.addLayer({
        id: coreLayerId,
        type: "line",
        source: activeSourceId,
        layout: { "line-join": "round", "line-cap": "round" },
        paint: {
          "line-color": "#10b981",
          "line-width": 5.5,
          "line-opacity": 1.0,
        },
      });
    }

    // Auto-fit bounds when planning
    if (!isNavigating) {
      const coords = activeRoute.geometry.coordinates;
      if (coords && coords.length > 0) {
        const bounds = coords.reduce(
          (acc: maplibregl.LngLatBounds, coord: [number, number]) => acc.extend(coord),
          new maplibregl.LngLatBounds(coords[0], coords[0])
        );
        map.fitBounds(bounds, { padding: { top: 120, bottom: 100, left: 60, right: 60 }, duration: 1000 });
      }
    }
  }, [routes, activeRouteIndex, mapLoaded, styleVersion, isNavigating, setActiveRouteIndex]);

  // Destination Marker
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapLoaded) return;

    if (destinationMarkerRef.current) {
      destinationMarkerRef.current.remove();
      destinationMarkerRef.current = null;
    }

    if (destination) {
      const el = document.createElement("div");
      el.className = "flex flex-col items-center group cursor-pointer";
      el.innerHTML = `
        <div class="px-2.5 py-1 rounded-xl bg-slate-900/95 border border-slate-700 text-[10px] font-bold text-slate-200 shadow-xl mb-1 whitespace-nowrap backdrop-blur-md">
          Destination
        </div>
        <div class="w-7 h-7 rounded-full bg-emerald-500 border-2 border-white shadow-2xl flex items-center justify-center text-slate-950">
          <div class="w-2.5 h-2.5 rounded-full bg-slate-950"></div>
        </div>
        <div class="w-1 h-3 bg-emerald-600 rounded-b"></div>
      `;

      destinationMarkerRef.current = new maplibregl.Marker({ element: el, anchor: "bottom" })
        .setLngLat(destination)
        .addTo(map);
    }
  }, [destination, mapLoaded]);

  // Render Traffic Signal Markers from Live Envelopes
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapLoaded) return;

    signalMarkersRef.current.forEach((m) => m.remove());
    signalMarkersRef.current = [];

    if (!layers.signals) return;

    signals.forEach((sigEnvelope) => {
      const sig = sigEnvelope.value;
      const coords = sigEnvelope.geometry?.coordinates || [-97.1081, 32.7357];

      const el = document.createElement("div");
      el.className = "group relative cursor-pointer";

      const phaseColor =
        sig.predicted_phase === "GREEN"
          ? "bg-emerald-400 border-emerald-300 shadow-[0_0_8px_rgba(16,185,129,0.7)]"
          : sig.predicted_phase === "YELLOW"
          ? "bg-amber-400 border-amber-200 shadow-[0_0_8px_rgba(245,158,11,0.7)]"
          : "bg-rose-500 border-rose-300 shadow-[0_0_8px_rgba(244,63,94,0.7)]";

      el.innerHTML = `
        <div class="w-5 h-5 rounded-full bg-slate-900 border border-slate-700 flex items-center justify-center shadow-lg transition-transform transform group-hover:scale-125">
          <div class="w-2.5 h-2.5 rounded-full border ${phaseColor}"></div>
        </div>
        <div class="absolute bottom-full left-1/2 -translate-x-1/2 mb-1.5 hidden group-hover:block bg-slate-950/95 border border-slate-700/80 rounded-lg px-2 py-1 text-[11px] text-slate-200 shadow-xl whitespace-nowrap z-50">
          <div class="font-bold">${sig.intersection_name}</div>
          <div class="text-[10px] text-slate-400 font-mono">Predicted: ${sig.predicted_phase} (~${sig.predicted_seconds_remaining || 15}s)</div>
        </div>
      `;

      const marker = new maplibregl.Marker({ element: el })
        .setLngLat([coords[0], coords[1]])
        .addTo(map);

      signalMarkersRef.current.push(marker);
    });
  }, [signals, layers.signals, mapLoaded]);

  // Render User Location / Vehicle Marker
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapLoaded) return;

    if (!userMarkerRef.current) {
      const el = document.createElement("div");
      el.className = "relative flex items-center justify-center";
      el.innerHTML = `
        <div class="relative w-8 h-8 rounded-full bg-white shadow-2xl flex items-center justify-center border-2 border-slate-900">
          <div class="w-4 h-4 rounded-full bg-emerald-500 flex items-center justify-center">
            <div class="w-1.5 h-1.5 rounded-full bg-white"></div>
          </div>
          <div id="puck-arrow" class="absolute -top-2 left-1/2 -translate-x-1/2 w-0 h-0 border-l-[5px] border-l-transparent border-r-[5px] border-r-transparent border-b-[8px] border-b-emerald-600 transition-transform duration-300"></div>
        </div>
        <div class="absolute -inset-2 rounded-full border border-emerald-500/30 animate-ping pointer-events-none"></div>
      `;
      userMarkerRef.current = new maplibregl.Marker({ element: el })
        .setLngLat(userLocation)
        .addTo(map);
    } else {
      userMarkerRef.current.setLngLat(userLocation);
      const arrow = document.getElementById("puck-arrow");
      if (arrow) {
        arrow.style.transform = `translateX(-50%) rotate(${heading}deg)`;
      }
    }
  }, [userLocation, heading, mapLoaded]);

  // Dynamic Camera Controller
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapLoaded) return;

    const activeEnvelope = routes[activeRouteIndex];
    const activeRoute = activeEnvelope?.value;
    const step = activeRoute?.steps[currentStepIndex];

    if (isNavigating) {
      const targetBearing = step ? step.bearing : heading;
      map.easeTo({
        center: step ? (step.start_coordinate as [number, number]) : userLocation,
        zoom: 17.2,
        pitch: 52,
        bearing: targetBearing,
        duration: 1000,
      });
    } else {
      map.easeTo({
        pitch: 45,
        bearing: 0,
        duration: 800,
      });
    }
  }, [isNavigating, currentStepIndex, routes, activeRouteIndex, userLocation, heading, mapLoaded]);

  return (
    <div className="relative w-full h-full">
      <div ref={mapContainer} className="w-full h-full absolute inset-0 bg-[#090d16]" />
    </div>
  );
};
