import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  transpilePackages: ["@vitalos/shared-types"],
};

export default nextConfig;
