"use client";
import {FormEvent, useEffect, useState} from "react";
import {Player, withAccess} from "../lib/auth";

export default function PlayerProfile({player,onSaved}:{player:Player;onSaved:(player:Player)=>void}){
 const [editing,setEditing]=useState(false),[name,setName]=useState(player.name),[avatar,setAvatar]=useState<string|null>(player.avatar||null);
 const [file,setFile]=useState<File|null>(null),[error,setError]=useState(""),[busy,setBusy]=useState(false);
 useEffect(()=>{
  let active=true;
  withAccess("/api/community/profile","GET").then(r=>{
   if(active&&r.ok){setName(String(r.data.name||player.name));setAvatar(typeof r.data.avatar==="string"?r.data.avatar:null);}
  }).catch(()=>{});
  return()=>{active=false};
 },[player.email]);
 async function save(e:FormEvent){
  e.preventDefault();setError("");setBusy(true);
  try{
   const data=new FormData();data.set("display_name",name);
   if(file)data.set("avatar",file);
   const result=await withAccess("/api/community/profile","POST",data);
   if(!result.ok){setError(String(result.data.error||"Modification impossible."));return;}
   const nextName=String(result.data.name||name);
   const nextAvatar=typeof result.data.avatar==="string"?result.data.avatar:null;
   setName(nextName);setAvatar(nextAvatar);setFile(null);setEditing(false);
   onSaved({...player,name:nextName,avatar:nextAvatar});
  }catch{setError("Service indisponible.");}finally{setBusy(false);}
 }
 return <div className="player-profile">
  <div className="player-summary"><div className="player-avatar">{avatar?<img src={avatar} alt="Photo de profil"/>:<span>{name.charAt(0).toUpperCase()||"J"}</span>}</div>
   <div><h2>{player.name}</h2><p>{player.email}</p></div>
  </div>
  {!editing?<button className="outline profile-edit" onClick={()=>{setName(player.name);setEditing(true);setError("");}}>Modifier mon profil</button>:
   <form onSubmit={save}>
    <div className="account-fields">
     <label>Nom du joueur<input value={name} onChange={e=>setName(e.target.value)} minLength={2} maxLength={80} required/></label>
     <label>Photo de profil<input type="file" accept="image/jpeg,image/png,image/webp" onChange={e=>{
      const f=e.target.files?.[0]||null;
      if(f&&f.size>3*1024*1024){setError("La photo ne doit pas dépasser 3 Mo.");setFile(null);e.target.value="";return;}
      setError("");setFile(f);
     }}/></label>
     <small>JPG, PNG ou WebP, 3 Mo maximum.</small>
    </div>
    {error&&<p className="account-error">{error}</p>}
    <div className="account-actions"><button className="primary" disabled={busy}>Enregistrer</button>
     <button type="button" className="outline" onClick={()=>{setEditing(false);setFile(null);setName(player.name);setError("");}}>Annuler</button></div>
   </form>}
 </div>
}
