import {NextResponse} from "next/server";
export const dynamic="force-dynamic";
export async function GET(){
 try{
  const res=await fetch((process.env.DJANGO_API_URL||"http://127.0.0.1:8000")+"/api/catalog/",{cache:"no-store",signal:AbortSignal.timeout(2500)});
  if(!res.ok)return NextResponse.json({error:"Catalogue indisponible"},{status:503});
  return NextResponse.json(await res.json());
 }catch{return NextResponse.json({error:"Catalogue indisponible"},{status:503})}
}
