"use client";
import {FormEvent, useEffect, useState} from "react";
import {Player, withAccess} from "../lib/auth";
type Comment={id:number; body:string; author:string; avatar:string|null; created_at:string; mine:boolean};
export default function GameComments({slug,player,onLogin}:{slug:string;player:Player|null;onLogin:()=>void}){
 const [comments,setComments]=useState<Comment[]>([]),[body,setBody]=useState(""),[error,setError]=useState(""),[editing,setEditing]=useState(false),[busy,setBusy]=useState(false),[loading,setLoading]=useState(true);
 const path=`/api/community/games/${encodeURIComponent(slug)}/comments`;
 async function load(){
  try{
   const result=player?await withAccess(path,"GET"):null;
   const data=result?result.data:await fetch(path,{cache:"no-store"}).then(r=>r.ok?r.json():Promise.reject());
   if(result&&!result.ok)throw new Error();
   setComments(Array.isArray(data.comments)?data.comments as Comment[]:[]);
  }catch{setError("Commentaires indisponibles pour le moment.");}
  finally{setLoading(false);}
 }
 useEffect(()=>{setLoading(true);setError("");setEditing(false);setBody("");void load();},[slug,player?.email]);
 async function change(action:"save"|"delete"){
  setBusy(true);setError("");
  try{
   const r=await withAccess(path,"POST",action==="delete"?{action:"delete"}:{body});
   if(!r.ok){setError(String(r.data.error||"Modification impossible."));return;}
   if(r.data.visible===false)setError("Votre commentaire est masqué par la modération.");
   setBody("");setEditing(false);await load();
  }catch{setError("Service indisponible.");}finally{setBusy(false);}
 }
 const mine=comments.find(c=>c.mine);
 return <section className="game-comments">
  <div className="comments-heading"><strong>Commentaires</strong><small>{comments.length}</small></div>
  {player?(!mine||editing?<form onSubmit={(e:FormEvent)=>{e.preventDefault();void change("save");}}>
   <label className="comment-label">Votre commentaire<textarea value={body} onChange={e=>setBody(e.target.value)} maxLength={2000} required placeholder="Partagez votre avis sur ce jeu…"/></label>
   <div className="account-actions"><button className="primary" disabled={busy||!body.trim()}>Publier</button>
   {editing&&<button type="button" className="outline" onClick={()=>{setEditing(false);setBody("");}}>Annuler</button>}</div>
  </form>:<div className="comment-actions"><button onClick={()=>{setBody(mine.body);setEditing(true);}}>Modifier mon commentaire</button><button disabled={busy} onClick={()=>void change("delete")}>Supprimer</button></div>):
  <button className="account-library" onClick={onLogin}>Connectez-vous pour commenter →</button>}
  {error&&<p className="account-error">{error}</p>}
  {loading?<p>Chargement…</p>:comments.length===0?<p>Aucun commentaire pour le moment.</p>:comments.map(c=>
   <article className="comment-card" key={c.id}><div className="comment-author"><div className="comment-avatar">{c.avatar?<img src={c.avatar} alt=""/>:c.author.charAt(0).toUpperCase()}</div><div><strong>{c.author}</strong><small>{new Date(c.created_at).toLocaleDateString("fr-FR")}</small></div></div><p>{c.body}</p></article>)}
 </section>
}
