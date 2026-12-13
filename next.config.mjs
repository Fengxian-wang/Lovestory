/** @type {import('next').NextConfig} */
const basePath = process.env.NEXT_PUBLIC_BASE_PATH || "";

const nextConfig = {
  // GitHub Pages 只能托管静态文件，构建时直接导出 out/
  output: "export",
  trailingSlash: true,
  basePath,
  assetPrefix: basePath || undefined,
  // 这里是静态纪念站，构建时不再吞掉类型错误；本地 `npx tsc --noEmit` 保持 0 错误。
  eslint: {
    ignoreDuringBuilds: true,
  },
  images: {
    // Vercel 之外的静态托管也能正常显示图片
    unoptimized: true,
  },
}

export default nextConfig
