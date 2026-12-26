import {NextRequest, NextResponse} from "next/server";
export const dynamic = "force-dynamic";
type Context = {params: Promise<{path:string[]}>};

async function forward(request:NextRequest, context:Context){
 const path = (await context.params).path;
 const valid = (path.length===1 && path[0]==="profile") ||
  (path.length===3 && path[0]==="games" && /^[a-zA-Z0-9_-]+$/.test(path[1]) && path[2]==="comments");
 if(!valid) return NextResponse.json({error:"Introuvable."},{status:404});
 const headers:Record<string,string>={Accept:"application/json"};
 const authorization=request.headers.get("authorization");
 if(authorization) headers.Authorization=authorization;
 const target=request.method==="POST"
  ? (path[0]==="profile" ? "profile/update/" : `games/comments/submit/?slug=${encodeURIComponent(path[1])}`)
  : path.join("/")+"/";
 const init:RequestInit={method:request.method,headers,cache:"no-store"};
 if(request.method==="POST"){
  if(request.headers.get("content-type")?.includes("multipart/form-data")) init.body=await request.formData();
  else {headers["Content-Type"]="application/json";init.body=await request.text();}
 }
 try{
  const response=await fetch(`${process.env.DJANGO_API_URL||"http://127.0.0.1:8000"}/api/community/${target}`,init);
  return new NextResponse(await response.text(),{status:response.status,headers:{"Content-Type":"application/json"}});
 }catch{return NextResponse.json({error:"Service indisponible."},{status:503});}
}
export async function GET(request:NextRequest,context:Context){return forward(request,context);}
export async function POST(request:NextRequest,context:Context){return forward(request,context);}
