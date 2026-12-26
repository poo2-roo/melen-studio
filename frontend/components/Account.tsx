"use client";
import {FormEvent, useEffect, useState} from "react";
import PlayerProfile from "./PlayerProfile";
import {confirmTwoFactor, disableTwoFactor, loginAccount, logoutAccount, Player, registerAccount, setupTwoFactor, TwoFactorSetup, verifyTwoFactor} from "../lib/auth";

type Screen = "login" | "register" | "code" | "home" | "setup" | "recovery" | "disable";

export default function Account({player, onPlayer, onLibrary}:{player:Player|null; onPlayer:(player:Player|null)=>void; onLibrary:()=>void}) {
  const [screen, setScreen] = useState<Screen>(player ? "home" : "login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [code, setCode] = useState("");
  const [challenge, setChallenge] = useState("");
  const [setup, setSetup] = useState<TwoFactorSetup|null>(null);
  const [recovery, setRecovery] = useState<string[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!player) setScreen(current => current === "code" ? current : "login");
    else setScreen(current => (current === "login" || current === "register" || current === "code") ? "home" : current);
  }, [player]);

  function reset(next: Screen) {
    setScreen(next);
    setError("");
    setCode("");
    setPassword("");
  }

  async function submit(event: FormEvent, action: () => Promise<void>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {await action();}
    catch {setError("Authentification indisponible.");}
    finally {setBusy(false);}
  }

  async function signIn() {
    const result = await loginAccount(email, password);
    if ("error" in result) {setError(result.error || ""); return;}
    if ("challenge" in result && result.challenge) {setChallenge(result.challenge); reset("code"); return;}
    if ("player" in result && result.player) onPlayer(result.player);
    else setError("Connexion impossible.");
    setPassword("");
  }

  return <div className="account-preview">
    <div className="account-banner"><img src="/brand/melen-symbol.png" alt=""/><div><strong>Melen Studio</strong><small>Espace joueur</small></div></div>
    <div className="account-content">
      {!player && screen !== "code" && <div className="account-tabs" aria-label="Écrans du compte">
        <button className={screen==="login"?"selected":""} onClick={()=>reset("login")}>Connexion</button>
        <button className={screen==="register"?"selected":""} onClick={()=>reset("register")}>Inscription</button>
      </div>}
      {screen==="login" && <form onSubmit={event=>submit(event, signIn)}>
        <h2>Connexion</h2>
        <p>Retrouvez vos jeux et votre bibliothèque.</p>
        <div className="account-fields">
          <label>Adresse e-mail<input value={email} onChange={event=>setEmail(event.target.value)} type="email" autoComplete="username" required/></label>
          <label>Mot de passe<input value={password} onChange={event=>setPassword(event.target.value)} type="password" autoComplete="current-password" required/></label>
        </div>
        {error && <p className="account-error">{error}</p>}
        <button className="primary account-next" disabled={busy}>Se connecter</button>
      </form>}
      {screen==="register" && <form onSubmit={event=>submit(event, async()=>{
        const result = await registerAccount(name, email, password);
        if ("error" in result) {setError(result.error || ""); return;}
        onPlayer(result.player);
        setPassword("");
      })}>
        <h2>Créer un compte</h2>
        <p>Préparez votre espace joueur Melen Studio.</p>
        <div className="account-fields">
          <label>Nom du joueur<input value={name} onChange={event=>setName(event.target.value)} autoComplete="nickname" minLength={2} required/></label>
          <label>Adresse e-mail<input value={email} onChange={event=>setEmail(event.target.value)} type="email" autoComplete="email" required/></label>
          <label>Mot de passe<input value={password} onChange={event=>setPassword(event.target.value)} type="password" autoComplete="new-password" minLength={10} required/></label>
        </div>
        {error && <p className="account-error">{error}</p>}
        <button className="primary account-next" disabled={busy}>Créer le compte</button>
      </form>}
      {screen==="code" && <form onSubmit={event=>submit(event, async()=>{
        const result = await verifyTwoFactor(challenge, code);
        if ("error" in result) {setError(result.error || ""); return;}
        onPlayer(result.player);
        setCode("");
      })}>
        <h2>Code de vérification</h2>
        <p>Saisissez le code à 6 chiffres de votre application, ou un code de secours.</p>
        <div className="account-fields">
          <label>Code<input value={code} onChange={event=>setCode(event.target.value)} inputMode="numeric" autoComplete="one-time-code" required/></label>
        </div>
        {error && <p className="account-error">{error}</p>}
        <button className="primary account-next" disabled={busy}>Vérifier</button>
        <button type="button" className="account-library" onClick={()=>reset("login")}>Revenir à la connexion</button>
      </form>}
      {screen==="home" && player && <>
        <PlayerProfile player={player} onSaved={onPlayer}/>
        <p className="preview-note">{player.totpEnabled ? "Double authentification active." : "Double authentification inactive."}</p>
        <div className="account-actions">
          {player.totpEnabled
            ? <button className="outline" onClick={()=>reset("disable")}>Désactiver le 2FA</button>
            : <button className="primary" disabled={busy} onClick={()=>submit({preventDefault(){}} as FormEvent, async()=>{
                const result = await setupTwoFactor();
                if ("error" in result) {setError(result.error || ""); return;}
                setSetup(result.setup);
                reset("setup");
              })}>Activer le 2FA</button>}
          <button className="outline" onClick={async()=>{await logoutAccount(); onPlayer(null);}}>Se déconnecter</button>
        </div>
        {error && <p className="account-error">{error}</p>}
        <button className="account-library" onClick={onLibrary}>Voir ma bibliothèque →</button>
      </>}
      {screen==="setup" && setup && <form onSubmit={event=>submit(event, async()=>{
        const result = await confirmTwoFactor(code);
        if ("error" in result) {setError(result.error || ""); return;}
        setRecovery(result.recoveryCodes);
        onPlayer(result.player);
        setScreen("recovery");
        setCode("");
      })}>
        <h2>Activer le 2FA</h2>
        <p>Scannez ce QR code avec une application d’authentification, puis saisissez le code affiché.</p>
        <img className="account-qr" src={`data:image/png;base64,${setup.qrPng}`} alt="QR code de double authentification"/>
        <p className="account-secret">{setup.secret}</p>
        <div className="account-fields">
          <label>Code à 6 chiffres<input value={code} onChange={event=>setCode(event.target.value)} inputMode="numeric" autoComplete="one-time-code" required/></label>
        </div>
        {error && <p className="account-error">{error}</p>}
        <button className="primary account-next" disabled={busy}>Confirmer</button>
      </form>}
      {screen==="recovery" && <>
        <h2>Codes de secours</h2>
        <p>Conservez ces codes. Chacun ne fonctionne qu’une fois, et ils ne seront plus affichés.</p>
        <div className="recovery-codes">{recovery.map(item=><code key={item}>{item}</code>)}</div>
        <button className="primary account-next" onClick={()=>setScreen("home")}>Continuer</button>
      </>}
      {screen==="disable" && <form onSubmit={event=>submit(event, async()=>{
        const result = await disableTwoFactor(password, code);
        if ("error" in result) {setError(result.error || ""); return;}
        onPlayer(result.player);
        setPassword("");
        setCode("");
      })}>
        <h2>Désactiver le 2FA</h2>
        <p>Confirmez avec votre mot de passe et un code actuel.</p>
        <div className="account-fields">
          <label>Mot de passe<input value={password} onChange={event=>setPassword(event.target.value)} type="password" autoComplete="current-password" required/></label>
          <label>Code<input value={code} onChange={event=>setCode(event.target.value)} inputMode="numeric" autoComplete="one-time-code" required/></label>
        </div>
        {error && <p className="account-error">{error}</p>}
        <button className="primary account-next" disabled={busy}>Désactiver</button>
        <button type="button" className="account-library" onClick={()=>reset("home")}>Annuler</button>
      </form>}
    </div>
  </div>;
}
