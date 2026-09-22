import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
    "./index.html",
  ],
  theme: {
    extend: {
      colors: {
        background: "#0c1017",
        foreground: "#f1f5f9",
        card: "#121824",
        scenic: {
          mint: "#10b981",         // Primary soothing scenic route
          "mint-bright": "#34d399",
          amber: "#f59e0b",
          gold: "#fbbf24",
          slate: "#64748b",        // Alternative routes
          "slate-light": "#94a3b8",
          charcoal: "#161e2e",
        },
        highway: {
          green: "#15803d",        // Overhead highway signage green
          "green-dark": "#14532d",
          border: "#86efac",
        },
        cockpit: {
          obsidian: "#0b0f17",
          glass: "rgba(15, 22, 33, 0.88)",
          surface: "rgba(22, 30, 46, 0.85)",
          border: "rgba(255, 255, 255, 0.08)",
        }
      },
    },
  },
  plugins: [],
};
export default config;
