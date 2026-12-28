import { defineConfig } from "vitest/config";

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
