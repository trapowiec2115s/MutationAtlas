import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// base is relative so the static build works on GitHub Pages under /MutationAtlas/
export default defineConfig({
  plugins: [react()],
  base: "./",
  build: {
    chunkSizeWarningLimit: 5000,
    rollupOptions: { output: { manualChunks: { plotly: ["plotly.js-dist-min"], mol: ["3dmol"], react: ["react", "react-dom"] } } },
  },
});
