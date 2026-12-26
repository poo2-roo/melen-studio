import catalog from "./catalog.json";
export type Release = {version:string; channel:"full"|"demo"; platform:string; notes:string};
export type Product = {id:string; title:string; kind:"Jeu"|"Asset"; category:string; price:number; art:string; cover_url?:string|null; description:string; badge?:string; rating:string; releases?:Release[]};
export const products = catalog as Product[];
export const money=(n:number)=>n===0?"Gratuit":n.toLocaleString("fr-FR",{minimumFractionDigits:2,maximumFractionDigits:2})+" €";
