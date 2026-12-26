import {NextResponse} from "next/server";
export const dynamic="force-dynamic";
export async function GET(_request:Request, context:{params:Promise<{slug:string}>}){
 const {slug}=await context.params;
 try{
  const response=await fetch(`${process.env.DJANGO_API_URL||"http://127.0.0.1:8000"}/api/games/${encodeURIComponent(slug)}/download/`,{cache:"no-store",redirect:"manual"});
  const location=response.headers.get("location");
  if(response.status>=300&&response.status<400&&location)return NextResponse.redirect(location);
  if(!response.ok)return NextResponse.json({error:"Téléchargement indisponible."},{status:response.status});
  const headers=new Headers();
  for(const name of ["content-type","content-disposition","content-length"]){
   const value=response.headers.get(name);if(value)headers.set(name,value);
  }
  return new NextResponse(response.body,{status:response.status,headers});
 }catch{return NextResponse.json({error:"Téléchargement indisponible."},{status:503});}
}
