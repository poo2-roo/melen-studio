"use client";
import {useEffect,useState} from "react";
const walls=new Set(["2,1","2,2","2,3","5,2","6,2","4,4","6,5","1,5"]);
const lights=["1,2","4,1","7,3","3,5"];
export default function Demo(){
 const [pos,setPos]=useState([0,0]),[collected,setCollected]=useState<string[]>([]);
 const move=(dx:number,dy:number)=>setPos(old=>{
  const x=old[0]+dx,y=old[1]+dy,key=x+","+y;
  if(x<0||x>=8||y<0||y>=6||walls.has(key))return old;
  if(lights.includes(key))setCollected(c=>[...new Set([...c,key])]);
  return [x,y];
 });
 useEffect(()=>{
  const handler=(e:KeyboardEvent)=>{
   const dirs:Record<string,number[]>={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0]};
   if(dirs[e.key]){e.preventDefault();move(dirs[e.key][0],dirs[e.key][1])}
  };
  window.addEventListener("keydown",handler);return()=>window.removeEventListener("keydown",handler);
 },[]);
 return <><p>Déplacez le personnage avec les flèches et recueillez les quatre lumières.</p>
 <div className="game-grid">{Array.from({length:48},(_,i)=>{
  const x=i%8,y=Math.floor(i/8),k=x+","+y;
  return <div key={k} className={walls.has(k)?"tile wall":"tile"}>{pos[0]===x&&pos[1]===y?"◆":lights.includes(k)&&!collected.includes(k)?"✦":""}</div>
 })}</div>
 <p>{collected.length===4?"Bravo, toutes les lumières sont réunies !":`Lumières recueillies : ${collected.length} / 4`}</p>
 <div className="game-controls">{([["←",-1,0],["↑",0,-1],["↓",0,1],["→",1,0]] as [string,number,number][]).map(([label,x,y])=><button key={label} className="outline" onClick={()=>move(x,y)}>{label}</button>)}<button className="outline" onClick={()=>{setPos([0,0]);setCollected([])}}>Recommencer</button></div></>
}
