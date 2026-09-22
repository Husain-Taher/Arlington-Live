import { create } from "zustand";
import { LiveDataEnvelope, RouteValue, SignalValue, DataSourceInfo, BuildingValue } from "@/lib/api";
import { MapLayoutMode } from "@/lib/constants";

export type RoutingProfileType = "fastest" | "easiest" | "fewest_turns" | "fewest_intersections" | "most_predictable";

export interface NavigationState {
  // Positioning & Map Matching
  userLocation: [number, number]; // [lng, lat]
  heading: number;
  speedMph: number;
  isOffRoute: boolean;
  offRouteMeters: number;

  // Plan
  origin: [number, number];
  destination: [number, number] | null;
  destinationName: string;
  routes: LiveDataEnvelope<RouteValue>[];
  activeRouteIndex: number;
  selectedProfile: RoutingProfileType;

  // Active Navigation
  isNavigating: boolean;
  currentStepIndex: number;

  // Live Envelopes & Digital Twin
  signals: LiveDataEnvelope<SignalValue>[];
  buildings: LiveDataEnvelope<BuildingValue>[];
  selectedBuilding: LiveDataEnvelope<BuildingValue> | null;
  sources: DataSourceInfo[];

  // Map Basemap Layout
  mapLayout: MapLayoutMode;

  // Modals & Drawers
  layers: {
    traffic: boolean;
    signals: boolean;
    satellite: boolean;
    buildings3d: boolean;
  };
  soundEnabled: boolean;
  isAssistantOpen: boolean;
  isHealthDrawerOpen: boolean;

  // Actions
  setUserLocation: (loc: [number, number], heading?: number, speedMph?: number) => void;
  setOffRouteStatus: (isOff: boolean, meters?: number) => void;
  setDestination: (dest: [number, number], name: string) => void;
  setRoutes: (routes: LiveDataEnvelope<RouteValue>[]) => void;
  setActiveRouteIndex: (idx: number) => void;
  setSelectedProfile: (profile: RoutingProfileType) => void;
  setMapLayout: (layout: MapLayoutMode) => void;
  startNavigation: () => void;
  stopNavigation: () => void;
  setCurrentStepIndex: (idx: number) => void;
  setSignals: (signals: LiveDataEnvelope<SignalValue>[]) => void;
  setBuildings: (buildings: LiveDataEnvelope<BuildingValue>[]) => void;
  setSelectedBuilding: (bld: LiveDataEnvelope<BuildingValue> | null) => void;
  setSources: (sources: DataSourceInfo[]) => void;
  toggleLayer: (layer: "traffic" | "signals" | "satellite" | "buildings3d") => void;
  toggleSound: () => void;
  setAssistantOpen: (open: boolean) => void;
  setHealthDrawerOpen: (open: boolean) => void;
}

export const useNavigationStore = create<NavigationState>((set) => ({
  userLocation: [-97.1147, 32.7297], // UTA Campus
  heading: 0,
  speedMph: 28,
  isOffRoute: false,
  offRouteMeters: 0,
  origin: [-97.1147, 32.7297],
  destination: [-97.0928, 32.7473], // AT&T Stadium
  destinationName: "AT&T Stadium",
  routes: [],
  activeRouteIndex: 0,
  selectedProfile: "fastest",
  isNavigating: false,
  currentStepIndex: 0,
  signals: [],
  buildings: [],
  selectedBuilding: null,
  sources: [],
  mapLayout: "satellite",
  layers: {
    traffic: true,
    signals: true,
    satellite: true,
    buildings3d: true,
  },
  soundEnabled: true,
  isAssistantOpen: false,
  isHealthDrawerOpen: false,

  setUserLocation: (loc, heading = 0, speedMph = 28) => set({ userLocation: loc, heading, speedMph }),
  setOffRouteStatus: (isOff, meters = 0) => set({ isOffRoute: isOff, offRouteMeters: meters }),
  setDestination: (dest, name) => set({ destination: dest, destinationName: name }),
  setRoutes: (routes) => set({ routes, activeRouteIndex: 0, currentStepIndex: 0, isOffRoute: false }),
  setActiveRouteIndex: (idx) => set({ activeRouteIndex: idx, currentStepIndex: 0 }),
  setSelectedProfile: (profile) => set({ selectedProfile: profile }),
  setMapLayout: (layout) => set({ mapLayout: layout, layers: { ...useNavigationStore.getState().layers, satellite: layout === "satellite" } }),
  startNavigation: () => set({ isNavigating: true, currentStepIndex: 0 }),
  stopNavigation: () => set({ isNavigating: false, isOffRoute: false }),
  setCurrentStepIndex: (idx) => set({ currentStepIndex: idx }),
  setSignals: (signals) => set({ signals }),
  setBuildings: (buildings) => set({ buildings }),
  setSelectedBuilding: (selectedBuilding) => set({ selectedBuilding }),
  setSources: (sources) => set({ sources }),
  toggleLayer: (layer) =>
    set((state) => ({
      layers: { ...state.layers, [layer]: !state.layers[layer] },
    })),
  toggleSound: () => set((state) => ({ soundEnabled: !state.soundEnabled })),
  setAssistantOpen: (open) => set({ isAssistantOpen: open }),
  setHealthDrawerOpen: (open) => set({ isHealthDrawerOpen: open }),
}));
