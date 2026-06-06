import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        ink: "var(--color-ink)",
        surface: "var(--color-surface)",
        "surface-2": "var(--color-surface-2)",
        line: "var(--color-line)",
        "line-bright": "var(--color-line-bright)",
        muted: "var(--color-muted)",
        soft: "var(--color-soft)",
        text: "var(--color-text)",
        bright: "var(--color-bright)",
        signal: "var(--color-signal)",
        "signal-dim": "var(--color-signal-dim)",
        healthy: "var(--color-healthy)",
        p1: "var(--color-p1)",
        p2: "var(--color-p2)",
        p3: "var(--color-p3)",
        p4: "var(--color-p4)",
        info: "var(--color-info)",
      },
      fontFamily: {
        sans: ["var(--font-sans)", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "ui-monospace", "monospace"],
      },
      boxShadow: {
        card: "var(--shadow-card)",
        glow: "var(--shadow-glow)",
      },
      backgroundImage: {
        grid: "none",
      },
      keyframes: {
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(8px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "pulse-ring": {
          "0%": { boxShadow: "0 0 0 0 rgba(15,23,42,0.15)" },
          "70%": { boxShadow: "0 0 0 8px rgba(15,23,42,0)" },
          "100%": { boxShadow: "0 0 0 0 rgba(15,23,42,0)" },
        },
      },
      animation: {
        "fade-up": "fade-up 0.4s ease-out both",
        "pulse-ring": "pulse-ring 2s infinite",
      },
    },
  },
  plugins: [],
};
export default config;
