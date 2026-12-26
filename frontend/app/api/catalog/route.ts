import {NextResponse} from "next/server";
export const dynamic="force-dynamic";
export async function GET(){
 try{
  const res=await fetch((process.env.DJANGO_API_URL||"http://127.0.0.1:8000")+"/api/catalog/",{cache:"no-store",signal:AbortSignal.timeout(30000)});
  if(!res.ok)return NextResponse.json({error:"Django a renvoyé une erreur",upstreamStatus:res.status},{status:503});
  return NextResponse.json(await res.json());
 }catch(error){
  const timeout=error instanceof Error && (error.name==="TimeoutError" || error.name==="AbortError");
  return NextResponse.json({error:timeout?"Délai de réponse Django dépassé":"Connexion à Django impossible"},{status:503});
 }
}
