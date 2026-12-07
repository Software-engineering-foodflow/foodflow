import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

const BACKEND_URL = (globalThis as typeof globalThis & {
  process?: { env?: Record<string, string | undefined> };
}).process?.env?.BACKEND_URL ?? "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    // 讓區網內的平板可以連線；proxy 維持同源，不開 CORS。
    host: true,
    proxy: {
      "/api": BACKEND_URL,
      "/health": BACKEND_URL,
    },
  },
  test: {
    include: ["src/**/*.{test,spec}.{ts,tsx}"],
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
    css: false,
    // npm run test:coverage 才會啟用；只量測 src/ 的程式碼，不設門檻。
    coverage: {
      provider: "v8",
      include: ["src/**/*.{ts,tsx}"],
      exclude: ["src/**/*.test.{ts,tsx}", "src/test/**", "src/**/*.d.ts"],
      reporter: ["text-summary", "html"],
    },
  },
});
