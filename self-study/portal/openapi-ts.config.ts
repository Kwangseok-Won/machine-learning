import { defineConfig } from "@hey-api/openapi-ts"

// One source for runtime validation and TypeScript (z.infer). The portal
// keeps its same-origin fetch transport for keepalive writes during pagehide.
export default defineConfig({
  input: "../api/openapi.json",
  output: "lib/generated",
  plugins: ["zod"],
})
