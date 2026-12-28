import { defineConfig } from "vite";

export default defineConfig({
  base: "/cad/",
  publicDir: false,
  worker: { format: "es" },
  build: {
    outDir: "dist",
    emptyOutDir: true,
    assetsInlineLimit: 0,
    sourcemap: true
  },
  test: {
    environment: "node"
  }
});
