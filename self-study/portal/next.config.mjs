/** @type {import('next').NextConfig} */
export default {
  devIndicators: false,
  poweredByHeader: false,
  async redirects() {
    return [
      {
        source: "/course",
        destination: "/course/index.html",
        permanent: false,
      },
    ]
  },
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: "http://127.0.0.1:8000/api/:path*",
      },
    ]
  },
}
