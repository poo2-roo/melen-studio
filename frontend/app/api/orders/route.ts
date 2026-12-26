import {NextRequest,NextResponse} from "next/server";
export const dynamic="force-dynamic";
async function forward(request:NextRequest, create:boolean){
 const headers:Record<string,string>={Accept:"application/json"};
 const authorization=request.headers.get("authorization");
 if(authorization)headers.Authorization=authorization;
 const init:RequestInit={method:request.method,headers,cache:"no-store"};
 if(create){headers["Content-Type"]="application/json";init.body=await request.text();}
 try{
  const response=await fetch(`${process.env.DJANGO_API_URL||"http://127.0.0.1:8000"}/api/orders/${create?"create/":""}`,init);
  return new NextResponse(await response.text(),{status:response.status,headers:{"Content-Type":"application/json"}});
 }catch{return NextResponse.json({error:"Commandes indisponibles."},{status:503});}
}
export async function GET(request:NextRequest){return forward(request,false);}
export async function POST(request:NextRequest){return forward(request,true);}
