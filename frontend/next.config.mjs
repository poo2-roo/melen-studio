const djangoUrl = process.env.DJANGO_API_URL || "http://127.0.0.1:8000";
const config = {
  async rewrites() {
    return [{source:"/media/:path*", destination:`${djangoUrl}/media/:path*`}];
  }
};
export default config;
