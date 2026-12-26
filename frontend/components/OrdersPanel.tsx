"use client";
import {useEffect,useState} from "react";
import {withAccess} from "../lib/auth";
import {money} from "../lib/products";

type Order={id:number;status:string;total:string;created_at:string;items:{title:string;price:string}[]};
const labels:Record<string,string>={pending:"En attente de paiement",paid:"Payée",cancelled:"Annulée"};

export default function OrdersPanel({email}:{email:string}){
 const [orders,setOrders]=useState<Order[]>([]);
 const [state,setState]=useState<"loading"|"ready"|"error">("loading");
 const [revision,setRevision]=useState(0);
 const [expanded,setExpanded]=useState<number|null>(null);
 useEffect(()=>{
  let active=true;
  setState("loading");
  withAccess("/api/orders","GET").then(r=>{
   if(!active)return;
   if(!r.ok||!Array.isArray(r.data.orders)){setState("error");return;}
   setOrders(r.data.orders as Order[]);setState("ready");
  }).catch(()=>{if(active)setState("error");});
  return()=>{active=false};
 },[email,revision]);
 return <section className="orders-panel">
  <div className="panel-tools"><h2>Historique des commandes</h2>
   <button className="text-action" onClick={()=>setRevision(v=>v+1)} disabled={state==="loading"}>Actualiser</button>
  </div>
  {state==="loading"?<p>Chargement…</p>:state==="error"?<p>Historique indisponible. Réessayez avec Actualiser.</p>:!orders.length?<p>Aucune commande pour le moment. Les produits gratuits se trouvent dans votre bibliothèque.</p>:
   orders.map(o=><article className="order-card" key={o.id}>
    <div><strong>Commande #{o.id}</strong><span className="order-status">{labels[o.status]||o.status}</span></div>
    <small>{new Date(o.created_at).toLocaleDateString("fr-FR")}</small>
    <b>{money(Number(o.total))}</b>
    <button className="text-action" aria-expanded={expanded===o.id} onClick={()=>setExpanded(expanded===o.id?null:o.id)}>{expanded===o.id?"Masquer le détail":"Voir le détail"}</button>
    {expanded===o.id&&<ul className="order-items">{o.items.map((i,index)=><li key={index}>{i.title} · {money(Number(i.price))}</li>)}</ul>}
   </article>)}
 </section>;
}
