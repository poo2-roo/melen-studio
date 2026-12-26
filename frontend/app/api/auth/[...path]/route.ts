import {NextRequest, NextResponse} from "next/server";

export const dynamic = "force-dynamic";

const ALLOWED = new Set(["register", "login", "verify", "refresh", "logout", "me", "2fa/setup", "2fa/confirm", "2fa/disable"]);

async function forward(request: NextRequest, path: string[]) {
  const key = path.join("/");
  if (!ALLOWED.has(key)) return NextResponse.json({error: "Introuvable"}, {status: 404});
  const headers: Record<string, string> = {Accept: "application/json"};
  const authorization = request.headers.get("authorization");
  if (authorization) headers.Authorization = authorization;
  const init: RequestInit = {method: request.method, headers, cache: "no-store"};
  if (request.method !== "GET" && request.method !== "HEAD") {
    headers["Content-Type"] = "application/json";
    init.body = await request.text();
  }
  try {
    const response = await fetch(`${process.env.DJANGO_API_URL || "http://127.0.0.1:8000"}/api/auth/${key}/`, init);
    const text = await response.text();
    return new NextResponse(text || "{}", {status: response.status, headers: {"Content-Type": "application/json"}});
  } catch {
    return NextResponse.json({error: "Authentification indisponible."}, {status: 503});
  }
}

type Context = {params: Promise<{path: string[]}>};

export async function GET(request: NextRequest, context: Context) {
  return forward(request, (await context.params).path);
}

export async function POST(request: NextRequest, context: Context) {
  return forward(request, (await context.params).path);
}
