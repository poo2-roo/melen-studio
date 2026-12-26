import {NextRequest,NextResponse} from "next/server";
export const dynamic="force-dynamic";
export async function GET(request:NextRequest,context:{params:Promise<{slug:string}>}){
 const {slug}=await context.params;
 const headers:Record<string,string>={Accept:"application/json"};
 const authorization=request.headers.get("authorization");
 if(authorization)headers.Authorization=authorization;
 try{
  const response=await fetch(`${process.env.DJANGO_API_URL||"http://127.0.0.1:8000"}/api/library/download/${encodeURIComponent(slug)}/`,{headers,cache:"no-store"});
  return new NextResponse(await response.text(),{status:response.status,headers:{"Content-Type":"application/json","Cache-Control":"no-store"}});
 }catch{return NextResponse.json({error:"Téléchargement indisponible."},{status:503});}
}
