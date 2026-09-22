import React from "react";
import { useNavigationStore } from "@/store/navigationStore";
import { TruthBadge } from "../ui/TruthBadge";
import { fetchRoutes } from "@/lib/api";
import { Building2, X, Navigation, MapPin, Layers, Info } from "lucide-react";
import clsx from "clsx";

export const LandmarkCard: React.FC = () => {
  const {
    selectedBuilding,
    setSelectedBuilding,
    origin,
    setDestination,
    setRoutes,
    selectedProfile,
  } = useNavigationStore();

  if (!selectedBuilding) return null;

  const bld = selectedBuilding.value;
  const coords = selectedBuilding.geometry?.coordinates?.[0]?.[0] as [number, number] || [-97.0928, 32.7473];
  const heightFt = Math.round(bld.height_meters * 3.28084);

  const handleNavigateHere = async () => {
    setDestination(coords, bld.name);
    try {
      const liveRoutes = await fetchRoutes(origin, coords, selectedProfile);
      setRoutes(liveRoutes);
    } catch (err) {
      console.error("Failed to generate routes to landmark:", err);
    }
    setSelectedBuilding(null);
  };

  const getCategoryColor = (cat: string) => {
    switch (cat.toLowerCase()) {
      case "stadium":
        return "bg-emerald-950/80 text-emerald-300 border-emerald-700/50";
      case "university":
        return "bg-blue-950/80 text-blue-300 border-blue-700/50";
      case "civic":
        return "bg-amber-950/80 text-amber-300 border-amber-700/50";
      case "entertainment":
        return "bg-violet-950/80 text-violet-300 border-violet-700/50";
      default:
        return "bg-slate-900 text-slate-300 border-slate-700";
    }
  };

  return (
    <div className="fixed bottom-6 left-1/2 -translate-x-1/2 z-40 max-w-md w-[calc(100%-2rem)] animate-fade-in pointer-events-auto">
      <div className="bg-[#090d16]/98 backdrop-blur-2xl border border-slate-800/90 rounded-3xl overflow-hidden shadow-2xl text-white ring-1 ring-white/10 flex flex-col">
        {/* Photo Banner if available */}
        {bld.photo_url && (
          <div className="relative w-full h-36 bg-slate-900 overflow-hidden">
            <img
              src={bld.photo_url}
              alt={bld.name}
              className="w-full h-full object-cover brightness-[0.88] hover:scale-105 transition-transform duration-700"
              loading="lazy"
              onError={(e) => {
                // If image fails to load, gracefully hide image container
                (e.target as HTMLElement).parentElement?.classList.add("hidden");
              }}
            />
            <div className="absolute inset-0 bg-gradient-to-t from-[#090d16] via-[#090d16]/40 to-transparent" />
            <div className="absolute top-3 left-3 flex items-center gap-2">
              <span className={clsx("text-[10px] uppercase font-extrabold px-2.5 py-1 rounded-full border backdrop-blur-md shadow-md", getCategoryColor(bld.category))}>
                {bld.icon || "🏛️"} {bld.category}
              </span>
              <TruthBadge state={selectedBuilding.status} confidence={selectedBuilding.confidence} />
            </div>
            <button
              onClick={() => setSelectedBuilding(null)}
              className="absolute top-3 right-3 p-1.5 rounded-full bg-black/60 hover:bg-black/80 text-slate-300 hover:text-white transition-colors backdrop-blur-md"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        )}

        <div className="p-5 flex flex-col gap-3.5">
          {/* Header (when photo is hidden or absent) */}
          {!bld.photo_url && (
            <div className="flex items-start justify-between gap-3">
              <div className="flex items-start gap-3 min-w-0">
                <div className="w-10 h-10 rounded-2xl bg-slate-900 border border-slate-700/80 flex items-center justify-center text-xl flex-shrink-0 mt-0.5 shadow-inner">
                  {bld.icon || "🏛️"}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className={clsx("text-[10px] uppercase font-extrabold px-2 py-0.5 rounded-full border", getCategoryColor(bld.category))}>
                      {bld.category}
                    </span>
                    <TruthBadge state={selectedBuilding.status} confidence={selectedBuilding.confidence} />
                  </div>
                  <h3 className="text-lg font-black text-slate-100 mt-1 truncate">
                    {bld.name}
                  </h3>
                </div>
              </div>

              <button
                onClick={() => setSelectedBuilding(null)}
                className="p-1.5 rounded-xl text-slate-400 hover:text-white hover:bg-slate-800/80 transition-colors"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
          )}

          {bld.photo_url && (
            <div>
              <h3 className="text-lg font-black text-slate-100 truncate">
                {bld.name}
              </h3>
              {bld.architectural_style && (
                <p className="text-[11px] text-emerald-400/90 font-medium mt-0.5 flex items-center gap-1.5">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 inline-block"></span>
                  <span>{bld.architectural_style}</span>
                </p>
              )}
            </div>
          )}

          {/* Height & Physical Dimensions Grid */}
          <div className="grid grid-cols-3 gap-2 bg-slate-900/60 border border-slate-800/80 rounded-2xl p-2.5 text-center">
            <div>
              <div className="text-sm font-black text-slate-100 font-mono">
                {heightFt} <span className="text-[10px] text-slate-400 font-normal">ft</span>
              </div>
              <div className="text-[9px] uppercase font-bold text-slate-500 tracking-wider mt-0.5">
                Roof Height
              </div>
            </div>

            <div className="border-x border-slate-800">
              <div className="text-sm font-black text-slate-100 font-mono">
                {bld.height_meters} <span className="text-[10px] text-slate-400 font-normal">m</span>
              </div>
              <div className="text-[9px] uppercase font-bold text-slate-500 tracking-wider mt-0.5">
                Metric
              </div>
            </div>

            <div>
              <div className="text-sm font-black text-emerald-400 font-mono">
                {bld.levels} <span className="text-[10px] text-slate-400 font-normal">floors</span>
              </div>
              <div className="text-[9px] uppercase font-bold text-slate-500 tracking-wider mt-0.5">
                Stories
              </div>
            </div>
          </div>

          {/* Capacity pill if available */}
          {bld.capacity && (
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-slate-900/80 border border-slate-800 text-xs text-slate-300">
              <span className="text-emerald-400 font-bold text-[10px] uppercase tracking-wider">Capacity:</span>
              <span className="font-semibold">{bld.capacity}</span>
            </div>
          )}

          {/* Address / Description */}
          {bld.address && (
            <div className="flex items-center gap-2 text-xs text-slate-400 truncate">
              <MapPin className="w-3.5 h-3.5 text-slate-500 flex-shrink-0" />
              <span className="truncate">{bld.address}</span>
            </div>
          )}

          {bld.description && (
            <p className="text-xs text-slate-300 leading-relaxed line-clamp-2">
              {bld.description}
            </p>
          )}

          {/* Actions */}
          <div className="flex items-center gap-3 pt-2 border-t border-slate-800/80">
            <div className="text-[10px] text-slate-500 font-mono truncate flex-1">
              source: {selectedBuilding.source.provider}
            </div>

            <button
              onClick={handleNavigateHere}
              className="py-2.5 px-5 rounded-2xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black text-xs tracking-wide shadow-lg shadow-emerald-500/20 flex items-center gap-2 transition-all transform active:scale-95 flex-shrink-0"
            >
              <Navigation className="w-3.5 h-3.5 fill-current" />
              <span>NAVIGATE HERE</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
