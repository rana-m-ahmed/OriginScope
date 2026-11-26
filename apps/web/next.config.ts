import type { NextConfig } from "next";
import path from "node:path";
const apiPort = Number(process.env.ORIGINSCOPE_API_PORT ?? 8000);
if (!Number.isInteger(apiPort) || apiPort < 1 || apiPort > 65535)
  throw new Error("ORIGINSCOPE_API_PORT must be a valid local port.");

const config: NextConfig = {
  poweredByHeader: false,
  turbopack: { root: path.resolve(process.cwd(), "../..") },
  experimental: { proxyClientMaxBodySize: 21 * 1024 * 1024 },
  async rewrites() {
    return [
      { source: "/api/:path*", destination: `http://127.0.0.1:${apiPort}/:path*` },
    ];
  },
};
export default config;
