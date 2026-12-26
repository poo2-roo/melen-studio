import type { Metadata } from "next";
import "./style.css";
export const metadata: Metadata = {title:"Melen Studio — Boutique indépendante",description:"Découvrez les jeux et outils de création du studio Melen Studio."};
export default function Layout({children}:{children:React.ReactNode}) {return <html lang="fr"><body>{children}</body></html>}
