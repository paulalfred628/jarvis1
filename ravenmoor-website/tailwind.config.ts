import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        raven: {
          bg: "#0c0c0c",
          surface: "#141414",
          border: "#222222",
          muted: "#555555",
          text: "#e8e8e0",
          dim: "#9a9a92",
        },
        mobility: "#4ade80",
        publishing: "#f59e0b",
        education: "#22d3ee",
        research: "#a78bfa",
        music: "#f87171",
      },
      fontFamily: {
        sans: ["var(--font-geist-sans)", "system-ui", "sans-serif"],
        mono: ["var(--font-geist-mono)", "monospace"],
      },
    },
  },
  plugins: [],
};

export default config;
