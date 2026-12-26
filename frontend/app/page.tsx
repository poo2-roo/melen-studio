"use client";
import {useEffect,useState} from "react";
import Demo from "../components/Demo";
import Account from "../components/Account";
import GameComments from "../components/GameComments";
import OrdersPanel from "../components/OrdersPanel";
import {Player,restoreSession,withAccess} from "../lib/auth";
import {products as seed,Product,money} from "../lib/products";
type IconName = "compass"|"game"|"box"|"library"|"heart"|"search"|"cart"|"user"|"chevron"|"left"|"right"|"play"|"star"|"grid"|"spark"|"settings"|"close"|"check"|"plus"|"chart"|"menu"|"download"|"shield";
const paths:Record<IconName,React.ReactNode>={
compass:<><circle cx="12" cy="12" r="9"/><path d="m15.8 8.2-2.2 5.4-5.4 2.2 2.2-5.4z"/></>,
game:<><path d="M7 8h10c3 0 4 4 5 8s-2 5-4 3l-3-3H9l-3 3c-2 2-5 1-4-3s2-8 5-8Z"/><path d="M7 11v5m-2.5-2.5h5m6-1h.1m2.9 2h.1"/></>,
box:<><path d="m12 3 9 5-9 5-9-5 9-5Zm-9 5v9l9 5 9-5V8m-9 5v9"/></>,
library:<><rect x="3" y="4" width="4" height="16" rx="1"/><path d="M10 4h4v16h-4zm7 1 3-1 3 15-4 1z"/></>,
heart:<path d="M20.5 8.5c0 4.5-8.5 11-8.5 11s-8.5-6.5-8.5-11a4.5 4.5 0 0 1 8.5-2 4.5 4.5 0 0 1 8.5 2Z"/>,
search:<><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></>,
cart:<><path d="M2 4h3l3 12h11l3-9H6"/><circle cx="10" cy="20" r="1"/><circle cx="18" cy="20" r="1"/></>,
user:<><circle cx="12" cy="8" r="4"/><path d="M4 21c0-5 3-8 8-8s8 3 8 8"/></>,
chevron:<path d="m7 10 5 5 5-5"/>,left:<path d="m15 6-6 6 6 6"/>,right:<path d="m9 6 6 6-6 6"/>,
play:<path d="m8 5 12 7-12 7Z"/>,star:<path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2-5.6-3-5.6 3 1.1-6.2L3 9.6l6.2-.9Z"/>,
grid:<><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></>,
spark:<path d="m12 2 2.5 7.5L22 12l-7.5 2.5L12 22l-2.5-7.5L2 12l7.5-2.5Z"/>,
settings:<><circle cx="12" cy="12" r="4"/><path d="m10 3-1 3-3 1-2 3 2 3-1 3 3 3 3-1 3 2 3-2 2-3 2-2-1-4-3-1-2-4Z"/></>,
close:<path d="m6 6 12 12M18 6 6 18"/>,check:<path d="m4 12 5 5L20 6"/>,plus:<path d="M12 4v16M4 12h16"/>,
chart:<><path d="M3 3v18h18M7 16l4-5 4 2 6-8"/></>,menu:<path d="M3 6h18M3 12h18M3 18h18"/>,
download:<><path d="M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4"/></>,shield:<path d="m12 2 9 4v6c0 5-5 9-9 11-4-2-9-6-9-11V6Z"/>
};
function Icon({name,size=20}:{name:IconName;size?:number}){return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden>{paths[name]}</svg>}
type View="Découvrir"|"Jeux"|"Assets"|"Bibliothèque"|"Favoris"|"Commandes"|"Administration";
const nav:[View,IconName][]=[["Découvrir","compass"],["Jeux","game"],["Assets","box"],["Bibliothèque","library"],["Favoris","heart"],["Commandes","cart"]];
function coverBackground(p:Product){
 const art=["ember","verdant","orbit","frost","dune","moss"].includes(p.art)?p.art:"moss";
 return `url(${JSON.stringify(p.cover_url||`/art/${art}.svg`)})`;
}
const featured=["ashen","wild","orbit"];
export default function Store(){
 const [view,setView]=useState<View>("Découvrir"),[items,setItems]=useState<Product[]>([]),[catalogStatus,setCatalogStatus]=useState<"loading"|"live"|"offline">("loading"),[slide,setSlide]=useState(0),[tab,setTab]=useState("Tout"),[query,setQuery]=useState(""),[cart,setCart]=useState<string[]>([]),[owned,setOwned]=useState<string[]>([]),[libraryStatus,setLibraryStatus]=useState<"guest"|"loading"|"ready"|"error">("guest"),[fav,setFav]=useState<string[]>([]),[modal,setModal]=useState<"cart"|"donate"|"account"|"detail"|"demo"|null>(null),[selected,setSelected]=useState<Product>(seed[0]),[notice,setNotice]=useState(""),[amount,setAmount]=useState(10),[menu,setMenu]=useState(false),[ready,setReady]=useState(false),[player,setPlayer]=useState<Player|null>(null);
 useEffect(()=>{try{const data=JSON.parse(localStorage.getItem("riftforge")||"{}");setCart(data.cart||[]);setFav(data.fav||[])}catch{} setReady(true); restoreSession().then(setPlayer);
 fetch("/api/catalog",{cache:"no-store"}).then(r=>{if(!r.ok)throw new Error("Catalogue indisponible");return r.json()}).then(d=>{
  if(!Array.isArray(d))throw new Error("Catalogue invalide");
  setItems(d);setCatalogStatus("live");
 }).catch(()=>{setItems([]);setCatalogStatus("offline")});},[]);
 useEffect(()=>{
  if(!player?.email)return;
  let active=true;
  withAccess("/api/community/profile","GET").then(r=>{
   if(active&&r.ok){
    const avatar=typeof r.data.avatar==="string"?r.data.avatar:null;
    const name=typeof r.data.name==="string"?r.data.name:player.name;
    setPlayer(current=>current&&current.email===player.email?{...current,name,avatar}:current);
   }
  }).catch(()=>{});
  return()=>{active=false};
 },[player?.email]);
 useEffect(()=>{
  let active=true;
  setOwned([]);
  if(!player?.email){setLibraryStatus("guest");return()=>{active=false};}
  setLibraryStatus("loading");
  withAccess("/api/library","GET").then(r=>{
   if(!active)return;
   if(!r.ok||!Array.isArray(r.data.product_ids)){setLibraryStatus("error");return;}
   setOwned(r.data.product_ids.filter((id):id is string=>typeof id==="string"));
   setLibraryStatus("ready");
  }).catch(()=>{if(active)setLibraryStatus("error");});
  return()=>{active=false};
 },[player?.email]);
 useEffect(()=>{if(ready)localStorage.setItem("riftforge",JSON.stringify({cart,fav}))},[cart,fav,ready]);
 useEffect(()=>{if(notice){const t=setTimeout(()=>setNotice(""),3200);return()=>clearTimeout(t)}},[notice]);
 const [category,setCategory]=useState("Toutes"),[sort,setSort]=useState("studio"),[priceFilter,setPriceFilter]=useState("Tous");
 const go=(v:View)=>{setView(v);setQuery("");setTab("Tout");setCategory("Toutes");setSort("studio");setPriceFilter("Tous");setMenu(false)};
 const acquire=async(p:Product)=>{
  if(!player){setNotice("Connecte-toi pour enregistrer ce produit dans ta bibliothèque.");setModal("account");return false;}
  try{
   const result=await withAccess("/api/library","POST",{product:p.id});
   if(!result.ok){setNotice(String(result.data.error||"Ajout impossible."));return false;}
   setOwned(current=>[...new Set([...current,p.id])]);setLibraryStatus("ready");
   return true;
  }catch{setNotice("Bibliothèque indisponible.");return false;}
 };
 const add=(p:Product)=>{
  if(owned.includes(p.id)){go("Bibliothèque");setModal(null);return;}
  if(p.price===0){
   void acquire(p).then(ok=>{if(ok){setNotice("Ajouté à votre bibliothèque");setModal(null);}});
  }else{setCart(current=>[...new Set([...current,p.id])]);setNotice("Ajouté au panier");}
 };
 const downloadFree=async(event:React.MouseEvent<HTMLAnchorElement>,p:Product)=>{
  if(!player||owned.includes(p.id))return;
  event.preventDefault();
  const href=event.currentTarget.href;
  if(await acquire(p))window.location.assign(href);
 };
 const [busy,setBusy]=useState(false);
 const createOrder=async()=>{
  if(!player){setModal("account");setNotice("Connecte-toi pour créer une commande.");return;}
  if(busy||!cart.length)return;
  setBusy(true);
  try{
   const r=await withAccess("/api/orders","POST",{products:cart});
   const order=r.data.order as {id?:number}|undefined;
   if(!r.ok||!order?.id){setNotice(String(r.data.error||"Commande impossible."));return;}
   setCart([]);setModal(null);setNotice(`Commande #${order.id} créée, en attente de paiement.`);go("Bibliothèque");
  }catch{setNotice("Commandes indisponibles.");}finally{setBusy(false);}
 };
 const downloadOwned=async(p:Product)=>{
  if(!player){setModal("account");return;}
  setBusy(true);
  try{
   const r=await withAccess(`/api/library/download/${encodeURIComponent(p.id)}`,"GET");
   if(!r.ok||typeof r.data.url!=="string"){setNotice(String(r.data.error||"Téléchargement indisponible."));return;}
   window.location.assign(r.data.url);
  }catch{setNotice("Téléchargement indisponible.");}finally{setBusy(false);}
 };
 const toggle=(id:string)=>setFav(f=>f.includes(id)?f.filter(x=>x!==id):[...f,id]);
 const spotlight=[...items.filter(p=>p.kind==="Jeu"&&featured.includes(p.id)),...items.filter(p=>p.kind==="Jeu"&&!featured.includes(p.id))].slice(0,3);
 const hero=spotlight[slide%Math.max(spotlight.length,1)]||items[0]||seed[0];
 const open=(p:Product)=>{setSelected(p);setModal("detail")};
 const filtered=items.filter(p=>(view!=="Jeux"||p.kind==="Jeu")&&(view!=="Assets"||p.kind==="Asset")&&(view!=="Bibliothèque"||owned.includes(p.id))&&(view!=="Favoris"||fav.includes(p.id))&&(tab==="Tout"||p.kind===(tab==="Jeux"?"Jeu":"Asset"))&&[p.title,p.category,p.kind].join(" ").toLowerCase().includes(query.toLowerCase()));
 const categories=Array.from(new Set(items.filter(p=>view==="Jeux"?p.kind==="Jeu":view==="Assets"?p.kind==="Asset":true).map(p=>p.category))).sort((a,b)=>a.localeCompare(b,"fr"));
 const sorted=filtered.filter(p=>(category==="Toutes"||p.category===category)&&(priceFilter==="Tous"||(priceFilter==="Gratuit"?p.price===0:p.price>0)));
 if(sort==="price-asc")sorted.sort((a,b)=>a.price-b.price);
 if(sort==="price-desc")sorted.sort((a,b)=>b.price-a.price);
 if(sort==="title")sorted.sort((a,b)=>a.title.localeCompare(b.title,"fr"));
 const shown=view==="Découvrir"&&!query&&tab==="Tout"&&sort==="studio"?sorted.filter(p=>p.kind==="Jeu").concat(sorted.filter(p=>p.kind==="Asset")):sorted;
 const total=items.filter(p=>cart.includes(p.id)).reduce((s,p)=>s+p.price,0);
 return <div className="shell">
 <aside className={menu?"sidebar visible":"sidebar"}>
 <div className="brand"><div className="brandmark"><img src="/brand/melen-symbol.png" alt=""/></div><div>MELEN STUDIO<small>INDEPENDENT STUDIO</small></div></div>
 <div className="side-label">ESPACE JOUEUR</div>
 <nav>{nav.map(([v,i])=><button key={v} className={view===v?"nav active":"nav"} onClick={()=>go(v)}><Icon name={i}/>{v}{v==="Favoris"&&fav.length>0&&<span className="count">{fav.length}</span>}</button>)}</nav>
 
 <div className="side-bottom"><div className="support"><div className="support-icon"><Icon name="heart" size={21}/></div><strong>Soutenir le studio</strong><p>Contribuez aux prochains univers indépendants.</p><button onClick={()=>setModal("donate")}>Faire un don <Icon name="right" size={15}/></button></div><div className="side-foot"><span className="online"/> Studio indépendant</div></div>
 </aside>
 <main>
 <header className="topbar"><button className="mobile-menu iconbtn" onClick={()=>setMenu(!menu)} aria-label="Menu"><Icon name="menu"/></button><div className="search"><Icon name="search" size={19}/><input value={query} onChange={e=>{setQuery(e.target.value);if(view==="Administration"||view==="Commandes"||view==="Bibliothèque"||view==="Favoris")setView("Découvrir")}} placeholder="Rechercher un jeu, un asset..." aria-label="Rechercher"/><kbd>⌕</kbd></div><div className="top-actions"><button className="iconbtn cartbtn" onClick={()=>setModal("cart")} aria-label="Panier"><Icon name="cart"/>{cart.length>0&&<span>{cart.length}</span>}</button><div className="divider"/><button className="profile" onClick={()=>setModal("account")}><span className="avatar">{player?.avatar?<img src={player.avatar} alt=""/>:<Icon name="user" size={18}/>}</span><span>{player?player.name:"Mon compte"}</span><Icon name="chevron" size={15}/></button></div></header>
 <div className="content">
 {catalogStatus==="offline"&&<div className="catalog-alert" role="status">Catalogue Django indisponible. Vérifiez que Django est lancé et que DJANGO_API_URL pointe vers son adresse.</div>}
 {catalogStatus==="loading"&&<div className="catalog-alert" role="status">Chargement du catalogue…</div>}
 {view==="Commandes"?<><div className="eyebrow">ESPACE JOUEUR</div><h1>Mes commandes</h1><p className="lead">Consultez vos achats et leur état.</p>{player?<OrdersPanel email={player.email}/>:<div className="catalog-alert">Connectez-vous pour consulter vos commandes. <button className="account-library" onClick={()=>setModal("account")}>Se connecter →</button></div>}</>:view==="Administration"?<><div className="eyebrow"><Icon name="chart" size={15}/> GESTION DU STUDIO</div><h1>Administration</h1><p className="lead">Aperçu du catalogue et des activités de la boutique.</p><div className="stats"><div><small>Produits</small><b>{items.length}</b></div><div><small>Jeux</small><b>{items.filter(p=>p.kind==="Jeu").length}</b></div><div><small>Assets</small><b>{items.filter(p=>p.kind==="Asset").length}</b></div></div><section className="admin-panel"><h2>Catalogue</h2><p className="lead">Gérez les produits, commandes et dons dans l’administration Django.</p><a className="primary admin-link" href={process.env.NEXT_PUBLIC_DJANGO_ADMIN_URL || "http://127.0.0.1:8000/admin/"} target="_blank" rel="noreferrer">Ouvrir l’administration Django <Icon name="right" size={16}/></a>{items.map(p=><div className="admin-row" key={p.id}><span>{p.title}</span><small>{p.kind}</small><b>{money(p.price)}</b></div>)}</section></>:<>
 <div className="page-head"><div><div className="eyebrow"><span className="eyeline"/> BOUTIQUE DU STUDIO</div><h1>{view==="Découvrir"?"Découvrez Melen Studio":view}</h1><p className="lead">{view==="Découvrir"?"Jeux indépendants et outils créatifs, réunis au même endroit.":view==="Bibliothèque"?"Retrouvez les produits de votre collection.":view==="Favoris"?"Vos découvertes enregistrées.":view==="Jeux"?"Explorez les univers du studio.":"Des ressources pour vos projets créatifs."}</p></div></div>
 {view==="Découvrir"&&!query&&spotlight.length>0&&<section className="hero" style={{backgroundImage:coverBackground(hero)}}>
 <div className="hero-shade"/>{hero.id==="ashen"&&!hero.cover_url&&<img className="traveler" src="/art/traveler.svg" alt=""/>}
 <div className="hero-copy"><div className="feature-tag"><Icon name="spark" size={14}/> SÉLECTION DU STUDIO</div><h2>{hero.title}</h2><div className="hero-cat">{hero.category} <span>·</span> PC</div><p>{hero.description}</p><div className="hero-buttons"><button className="primary" onClick={()=>open(hero)}><Icon name="play" size={17}/> Découvrir le jeu</button><button className="outline" onClick={()=>add(hero)}><Icon name={hero.price===0?"download":"cart"} size={17}/>{hero.price===0?"Obtenir":money(hero.price)}</button></div></div>
 <div className="slide-controls"><div className="dots">{spotlight.map((p,i)=><button aria-label={"Sélection "+(i+1)} className={i===slide?"current":""} onClick={()=>setSlide(i)} key={p.id}/>)}</div><button aria-label="Précédent" onClick={()=>setSlide((slide+spotlight.length-1)%Math.max(spotlight.length,1))}><Icon name="left" size={16}/></button><button aria-label="Suivant" onClick={()=>setSlide((slide+1)%Math.max(spotlight.length,1))}><Icon name="right" size={16}/></button></div>
 </section>}
 {view==="Bibliothèque"&&libraryStatus==="guest"&&<div className="catalog-alert">Connecte-toi pour retrouver ta bibliothèque sur tes appareils. <button className="account-library" onClick={()=>setModal("account")}>Se connecter →</button></div>}
 {view==="Bibliothèque"&&libraryStatus==="error"&&<div className="catalog-alert">La bibliothèque est indisponible. Actualise la page pour réessayer.</div>}
 <section className="catalog"><div className="catalog-head"><div><div className="section-kicker"><Icon name="grid" size={14}/> CATALOGUE</div><h2>{query?"Résultats de recherche":view==="Découvrir"?"À explorer":view==="Bibliothèque"?"Mes produits":view==="Favoris"?"Mes favoris":"Tous les produits"}</h2></div>
 {view==="Découvrir"&&<div className="tabs">{["Tout","Jeux","Assets"].map(t=><button className={tab===t?"selected":""} key={t} onClick={()=>setTab(t)}>{t}</button>)}</div>}</div>
 {(view==="Découvrir"||view==="Jeux"||view==="Assets")&&<div className="catalog-filters">
 <label>Catégorie<select value={category} onChange={e=>setCategory(e.target.value)}><option>Toutes</option>{categories.map(c=><option key={c}>{c}</option>)}</select></label>
 <label>Prix<select value={priceFilter} onChange={e=>setPriceFilter(e.target.value)}>{["Tous","Gratuit","Payant"].map(v=><option key={v}>{v}</option>)}</select></label>
 <label>Trier<select value={sort} onChange={e=>setSort(e.target.value)}><option value="studio">Sélection du studio</option><option value="title">Nom A–Z</option><option value="price-asc">Prix croissant</option><option value="price-desc">Prix décroissant</option></select></label>
 <button onClick={()=>{setCategory("Toutes");setPriceFilter("Tous");setSort("studio");setTab("Tout");setQuery("");}}>Réinitialiser</button>
 </div>}
 {shown.length===0?<div className="empty">Aucun produit à afficher.</div>:<div className="cards">{shown.map(p=><article className="card" key={p.id}><div className="cover" style={{backgroundImage:coverBackground(p)}}><button className="cover-open" aria-label={"Découvrir "+p.title} onClick={()=>open(p)}/><span className="kind"><Icon name={p.kind==="Jeu"?"game":"box"} size={13}/> {p.kind}</span><button className={fav.includes(p.id)?"fav filled":"fav"} aria-label="Favori" onClick={()=>toggle(p.id)}><Icon name="heart" size={16}/></button></div><div className="card-body"><div className="card-cat">{p.category}</div><button className="card-title" onClick={()=>open(p)}>{p.title}</button><div className="card-foot"><span className={p.price===0?"free":"price"}>{owned.includes(p.id)?"Possédé":money(p.price)}</span><span className="rating"><Icon name="star" size={14}/> {p.rating}</span></div></div></article>)}</div>}
 </section>
 </>}
 <footer>© 2026 Melen Studio <span>·</span> Créé pour les passionnés</footer>
 </div></main>
 {notice&&<div className="toast"><Icon name="check" size={18}/> {notice}</div>}
 {modal&&<div className="overlay" onClick={()=>setModal(null)}><div className="dialog" role="dialog" aria-modal="true" onClick={e=>e.stopPropagation()}><button className="close" onClick={()=>setModal(null)} aria-label="Fermer"><Icon name="close"/></button>
 {modal==="detail"&&<><div className="detail-art" style={{backgroundImage:coverBackground(selected)}}/><div className="dialog-content"><div className="section-kicker">{selected.category}</div><h2>{selected.title}</h2><p>{selected.description}</p>{selected.releases&&selected.releases.length>0&&<div className="release-list"><strong>Versions disponibles</strong>{selected.releases.map((r,i)=><div key={i}><span>{r.version} · {r.channel==="demo"?"Démo":"Version complète"}</span><small>{({windows:"Windows",linux:"Linux",mac:"macOS",universal:"Multiplateforme",other:"Autre"} as Record<string,string>)[r.platform]||r.platform}</small>{r.notes&&<p>{r.notes}</p>}</div>)}</div>}{selected.kind==="Jeu"&&selected.releases?.some(r=>r.channel==="demo")&&<a className="outline demo-button" href={`/api/games/${encodeURIComponent(selected.id)}/demo`}><Icon name="download" size={17}/> Télécharger la démo</a>}{selected.kind==="Jeu"&&selected.price===0&&selected.releases?.some(r=>r.channel==="full")
 ? <a className="primary download-button" href={`/api/games/${encodeURIComponent(selected.id)}/download`} onClick={event=>void downloadFree(event,selected)}><Icon name="download" size={17}/> Télécharger le jeu</a>
 : owned.includes(selected.id)&&selected.releases?.some(r=>r.channel==="full")
 ? <button className="primary" disabled={busy} onClick={()=>void downloadOwned(selected)}><Icon name="download" size={17}/> Télécharger depuis ma bibliothèque</button>
 : <button className="primary" onClick={()=>add(selected)}><Icon name="cart" size={17}/> {owned.includes(selected.id)?"Voir ma bibliothèque":selected.price===0?"Obtenir gratuitement":"Ajouter au panier · "+money(selected.price)}</button>}{selected.kind==="Jeu"&&<GameComments key={selected.id} slug={selected.id} player={player} onLogin={()=>setModal("account")}/>}</div></>}
 {modal==="demo"&&<div className="dialog-content"><h2>Démo interactive</h2><Demo/></div>}
 {modal==="cart"&&<div className="dialog-content"><h2>Votre panier</h2>{cart.length===0?<p>Votre panier est vide.</p>:<>{items.filter(p=>cart.includes(p.id)).map(p=><div className="admin-row" key={p.id}><span>{p.title}</span><b>{money(p.price)}</b><button onClick={()=>setCart(cart.filter(id=>id!==p.id))}>Retirer</button></div>)}<h3>Total · {money(total)}</h3><p>La commande sera enregistrée en attente de paiement. SASPay n’est pas encore disponible.</p><button className="primary" disabled={busy} onClick={()=>void createOrder()}>Créer la commande</button></>}</div>}
 {modal==="donate"&&<div className="dialog-content"><h2>Soutenir Melen Studio</h2><p>Choisissez un montant pour contribuer au studio.</p><input type="number" min="1" value={amount} onChange={e=>setAmount(Number(e.target.value))}/><p>Paiement de démonstration.</p><button className="primary" disabled={amount<1} onClick={()=>{setModal(null);setNotice("Don de démonstration enregistré")}}>Simuler un don</button></div>}
 {modal==="account"&&<Account player={player} onPlayer={setPlayer} onLibrary={()=>{setModal(null);go("Bibliothèque")}}/>}
 </div></div>}
 </div>
}
