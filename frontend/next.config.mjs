const djangoUrl = process.env.DJANGO_API_URL || "http://127.0.0.1:8000";
const config = {
  async rewrites() {
    return [{source:"/media/avatars/:path*", destination:`${djangoUrl}/media/avatars/:path*`}];
  }
};
export default config;
