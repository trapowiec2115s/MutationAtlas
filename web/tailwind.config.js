/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: { 950: "#0c0d0f", 900: "#121417", 850: "#171a1e", 800: "#1d2025", 700: "#2a2e35", 600: "#3a3f47", 500: "#5b616b", 400: "#8a909a", 300: "#b4b9c1", 200: "#d6d9de", 100: "#eceef1" },
        teal: { 400: "#2dd4bf", 500: "#14b8a6" },
        violet: { 300: "#c4b5fd", 400: "#a78bfa", 500: "#8b5cf6" },
        amber: { 300: "#fcd34d", 400: "#fbbf24" },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "Segoe UI", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "Consolas", "monospace"],
      },
    },
  },
  plugins: [],
};
