import React, { useState, useEffect } from "react";
import { useNavigationStore, RoutingProfileType } from "@/store/navigationStore";
import { searchPlaces, fetchRoutes, LiveDataEnvelope, PlaceValue } from "@/lib/api";
import { Search, Navigation, Sparkles, MapPin, Check, Route } from "lucide-react";
import clsx from "clsx";

export const SearchBar: React.FC = () => {
  const {
    origin,
    destination,
    setDestination,
    routes,
    setRoutes,
    activeRouteIndex,
    setActiveRouteIndex,
    selectedProfile,
    setSelectedProfile,
    startNavigation,
    setAssistantOpen,
  } = useNavigationStore();

  const [query, setQuery] = useState("");
  const [results, setResults] = useState<LiveDataEnvelope<PlaceValue>[]>([]);
  const [isOpen, setIsOpen] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!query.trim()) {
      setResults([]);
      return;
    }
    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        const res = await searchPlaces(query);
        setResults(res);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }, 250);
    return () => clearTimeout(timer);
  }, [query]);

  const handleSelectPlace = async (placeEnvelope: LiveDataEnvelope<PlaceValue>) => {
    const coords = placeEnvelope.geometry?.coordinates as [number, number];
    if (!coords) return;

    setDestination(coords, placeEnvelope.value.name);
    setQuery(placeEnvelope.value.name);
    setIsOpen(false);

    try {
      const candidates = await fetchRoutes(origin, coords, selectedProfile);
      setRoutes(candidates);
    } catch (e) {
      console.error(e);
    }
  };

  const handleProfileChange = async (profile: RoutingProfileType) => {
    setSelectedProfile(profile);
    if (destination) {
      try {
        const candidates = await fetchRoutes(origin, destination, profile);
        setRoutes(candidates);
      } catch (e) {
        console.error(e);
      }
    }
  };

  const activeEnvelope = routes[activeRouteIndex];
  const activeRoute = activeEnvelope?.value;

  const profileList: { id: RoutingProfileType; label: string; short: string }[] = [
    { id: "fastest", label: "Fastest", short: "Fast" },
    { id: "easiest", label: "Easiest", short: "Easy" },
    { id: "fewest_turns", label: "Fewest Turns", short: "Few Turns" },
    { id: "fewest_intersections", label: "Fewest Signals", short: "Signals" },
    { id: "most_predictable", label: "Predictable", short: "Predictable" },
  ];

  return (
    <div className="flex flex-col gap-3 max-w-xl w-full">
      {/* Search Input Box (Frosted Scenic Slate) */}
      <div className="relative bg-[#090d16]/95 backdrop-blur-2xl border border-slate-800 rounded-3xl p-2.5 shadow-2xl flex items-center gap-3">
        <div className="w-10 h-10 rounded-2xl bg-slate-900 border border-slate-700/60 flex items-center justify-center text-slate-300">
          <Search className="w-4 h-4" />
        </div>

        <input
          type="text"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setIsOpen(true);
          }}
          onFocus={() => setIsOpen(true)}
          placeholder="Search Arlington destinations (e.g. AT&T Stadium, UTA, Parks Mall)..."
          className="bg-transparent border-none outline-none text-slate-100 placeholder-slate-500 flex-1 text-sm font-medium"
        />

        {/* AI Assistant trigger */}
        <button
          onClick={() => setAssistantOpen(true)}
          className="p-2.5 rounded-2xl bg-slate-900/80 hover:bg-slate-800 text-slate-300 border border-slate-700/50 transition-colors flex items-center gap-1.5 text-xs font-semibold"
          title="Open Arlington Copilot"
        >
          <Sparkles className="w-4 h-4 text-emerald-400" />
          <span className="hidden sm:inline">Copilot</span>
        </button>
      </div>

      {/* Autocomplete Dropdown from Live OSM */}
      {isOpen && results.length > 0 && (
        <div className="bg-[#090d16]/98 backdrop-blur-2xl border border-slate-800 rounded-3xl p-2 shadow-2xl max-h-80 overflow-y-auto z-40">
          {results.map((p) => (
            <button
              key={p.entity_id}
              onClick={() => handleSelectPlace(p)}
              className="w-full text-left p-3 rounded-2xl hover:bg-slate-900/80 transition-colors flex items-start gap-3 border-b border-slate-900/50 last:border-none"
            >
              <div className="w-8 h-8 rounded-xl bg-slate-900 flex items-center justify-center text-emerald-400 flex-shrink-0 mt-0.5">
                <MapPin className="w-4 h-4" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="text-sm font-bold text-slate-100 truncate">{p.value.name}</div>
                <div className="text-xs text-slate-400 truncate">{p.value.display_name}</div>
                <div className="text-[10px] text-slate-500 font-mono mt-0.5">
                  source: {p.source.provider} • {p.status}
                </div>
              </div>
            </button>
          ))}
        </div>
      )}

      {/* Routing Profiles & Alternatives Cockpit */}
      {activeRoute && (
        <div className="bg-[#090d16]/95 backdrop-blur-2xl border border-slate-800 rounded-3xl p-3.5 shadow-2xl flex flex-col gap-3">
          {/* Header with Source Provenance */}
          <div className="flex items-center justify-between text-xs text-slate-400 font-semibold px-1">
            <span className="flex items-center gap-2">
              <span className="tracking-wider uppercase text-[11px] text-slate-300">Live Routes</span>
              <span className="text-[10px] text-emerald-400 font-mono uppercase bg-emerald-950/60 px-2 py-0.5 rounded-full border border-emerald-800/40">
                {activeEnvelope.source.provider}
              </span>
            </span>
            <span className="text-emerald-400 font-medium text-xs">
              {activeRoute.traffic_status} Traffic
            </span>
          </div>

          {/* 5 Profile Filter Pills */}
          <div className="grid grid-cols-3 sm:grid-cols-5 gap-1.5">
            {profileList.map((prof) => {
              const score = activeRoute.utility_scores[prof.id];
              return (
                <button
                  key={prof.id}
                  onClick={() => handleProfileChange(prof.id)}
                  className={clsx(
                    "py-2 px-2 rounded-2xl text-xs font-bold transition-all flex flex-col items-center justify-center text-center",
                    selectedProfile === prof.id
                      ? "bg-emerald-600 text-white shadow-md shadow-emerald-950"
                      : "bg-slate-900/60 hover:bg-slate-800/60 text-slate-400"
                  )}
                >
                  <span className="truncate w-full">{prof.short}</span>
                  {score !== undefined && (
                    <span className="text-[9px] opacity-75 mt-0.5">
                      {Math.round(score)} pts
                    </span>
                  )}
                </button>
              );
            })}
          </div>

          {/* Multi-Route Alternatives Comparison Cards (if multiple candidates exist) */}
          {routes.length > 1 && (
            <div className="flex flex-col gap-1.5 pt-1 border-t border-slate-800/70">
              <span className="text-[10px] uppercase font-bold text-slate-500 tracking-wider px-1">
                Route Options ({routes.length})
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {routes.map((rtEnv, idx) => {
                  const rt = rtEnv.value;
                  const isActive = idx === activeRouteIndex;
                  const fastestDuration = routes[0]?.value?.duration_minutes || rt.duration_minutes;
                  const timeDeltaMin = rt.duration_minutes - fastestDuration;

                  return (
                    <button
                      key={idx}
                      onClick={() => setActiveRouteIndex(idx)}
                      className={clsx(
                        "p-2.5 rounded-2xl text-left transition-all border flex items-center justify-between",
                        isActive
                          ? "bg-emerald-950/40 border-emerald-500/60 shadow-lg shadow-emerald-950/40"
                          : "bg-slate-900/40 hover:bg-slate-900/80 border-slate-800 text-slate-400"
                      )}
                    >
                      <div className="min-w-0 flex-1">
                        <div className="flex items-center gap-2">
                          <span className={clsx("text-xs font-bold truncate", isActive ? "text-emerald-300" : "text-slate-200")}>
                            via {rt.name}
                          </span>
                          {isActive && (
                            <span className="w-4 h-4 rounded-full bg-emerald-500 flex items-center justify-center text-slate-950 flex-shrink-0">
                              <Check className="w-2.5 h-2.5 stroke-[3]" />
                            </span>
                          )}
                        </div>
                        <div className="text-[11px] text-slate-400 mt-0.5 flex items-center gap-2">
                          <span className="font-semibold text-slate-200">{Math.round(rt.duration_minutes)} min</span>
                          {idx > 0 && timeDeltaMin > 0.3 && (
                            <span className="text-amber-400/90 font-mono text-[10px]">
                              +{timeDeltaMin.toFixed(1)}m
                            </span>
                          )}
                          <span>•</span>
                          <span>{rt.distance_miles} mi</span>
                        </div>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Active Route Summary & Scenic Drive Button */}
          <div className="flex items-center justify-between pt-2 border-t border-slate-800/80">
            <div>
              <div className="text-xl font-black text-slate-100 font-mono">
                {Math.round(activeRoute.duration_minutes)} min{" "}
                <span className="text-slate-400 text-sm font-normal">
                  ({activeRoute.distance_miles} mi)
                </span>
              </div>
              <div className="text-xs text-slate-400 truncate max-w-[220px]">
                via {activeRoute.name}
              </div>
            </div>

            <button
              onClick={startNavigation}
              className="py-3 px-6 rounded-2xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black text-sm tracking-wide shadow-xl shadow-emerald-500/20 flex items-center gap-2 transition-all transform active:scale-95"
            >
              <Navigation className="w-4 h-4 fill-current" />
              <span>START DRIVE</span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
