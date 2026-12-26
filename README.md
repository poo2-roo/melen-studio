# Melen Studio Studio

Boutique de démonstration pour un studio indépendant. Le nom Melen Studio, les titres, les prix et les illustrations sont des exemples personnalisables.

## Fonctionnalités disponibles

- Vitrine responsive avec sélection du studio, catalogue de jeux et d’assets, recherche et filtres.
- Fiches produit, favoris, panier, bibliothèque locale et prototype de démo interactive.
- Simulation de commande et de don, sans débit réel.
- API de catalogue Django et interface d’administration Django pour les produits, commandes, droits de possession et dons.
- PostgreSQL via une URL de connexion Supabase, avec SQLite par défaut pour le développement.

## Démarrage

Prérequis Node.js 20 ou supérieur et Python 3.12 ou supérieur.

Dans un premier terminal

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe backend/manage.py migrate
.\.venv\Scripts\python.exe backend/manage.py seed_store
.\.venv\Scripts\python.exe backend/manage.py runserver
~~~

Dans un second terminal

~~~powershell
npm install
npm run dev
~~~

Ouvrir http://localhost:3000. L’administration Django est accessible à http://127.0.0.1:8000/admin/ avec un compte administrateur Django créé pour le projet.

## Supabase

Fournir l’URL PostgreSQL du projet dans la variable d’environnement DATABASE_URL avant de lancer Django. Sans cette variable, Django utilise backend/db.sqlite3. Installer les dépendances Python indiquées dans backend/requirements.txt et exécuter les migrations sur la base choisie.

Les variables DJANGO_API_URL et NEXT_PUBLIC_DJANGO_ADMIN_URL permettent d’adapter les adresses du serveur Django et de son administration. Le frontend utilise les exemples locaux lorsque l’API est indisponible.

Sur Vercel, Django ajoute automatiquement `VERCEL_URL`, `VERCEL_BRANCH_URL` et `VERCEL_PROJECT_PRODUCTION_URL` à `ALLOWED_HOSTS`, et `DEBUG` est toujours désactivé. Pour un domaine personnalisé, ajoutez son nom d’hôte à `DJANGO_ALLOWED_HOSTS` (n’incluez ni protocole ni chemin). Définissez également `DJANGO_SECRET_KEY` et `STOREFRONT_URL` dans les variables d’environnement Vercel. Si `STOREFRONT_URL` est absent, la racine de l’API affiche un état de santé plutôt que de rediriger vers localhost.

## État des intégrations

Le panier, les favoris et les acquisitions simulées sont conservés dans le navigateur. Ils ne constituent pas des commandes réelles enregistrées dans Django. Le mini-jeu est un prototype générique destiné à illustrer le bouton de test. Aucun fichier de jeu ou d’asset commercial n’est fourni.

La connexion joueur utilise des jetons JWT (accès 15 minutes, rafraîchissement 14 jours, rotation à chaque renouvellement). La double authentification TOTP s’active depuis l’espace joueur : QR code, code à 6 chiffres, puis 8 codes de secours à usage unique. Le paiement réel SASPay reste à intégrer. Plusieurs services portent le nom SASPay. Il faut confirmer le prestataire retenu et disposer de son accès marchand et de sa documentation contractuelle. Le paiement de démonstration ne contacte aucun prestataire. Le modèle de données Django prépare les entités de commande et de possession.

Documentation consultée pour SasaPay Kenya, à confirmer selon le prestataire choisi https://docs.sasapay.app/docs/getting-started?country=ke

## Vérifications

~~~powershell
python backend/manage.py test store
python backend/manage.py check
npm run build
~~~

Les couvertures vectorielles sont générées localement par generate_art.py. Les données initiales se trouvent dans frontend/lib/catalog.json.
"# melen-studio" 

## Fichiers et versions Cloudflare R2

Le dashboard propose **Fichiers et versions**. Une version associe un produit, un numéro, une édition (complète ou démo), une plateforme et un fichier. Elle peut également être ajoutée depuis la fiche du produit.

### Configuration

Créer un bucket R2 et une clé API S3 avec accès lecture/écriture au bucket. Copier `.env.example` en `.env`, puis renseigner ces paramètres dans `.env` à la racine du projet. Django charge ce fichier au démarrage; les variables déjà définies dans l’environnement restent prioritaires. Ne jamais committer `.env` ni placer les clés dans le frontend.

~~~dotenv
R2_ACCOUNT_ID=VOTRE_ACCOUNT_ID
R2_ACCESS_KEY_ID=VOTRE_ACCESS_KEY_ID
R2_SECRET_ACCESS_KEY=VOTRE_SECRET_ACCESS_KEY
R2_BUCKET_NAME=melen-games
~~~

Depuis la racine du dépôt, vérifier l’accès avant de lancer Django

~~~powershell
.\.venv\Scripts\python.exe backend/manage.py check
.\.venv\Scripts\python.exe backend/manage.py check_r2
.\.venv\Scripts\python.exe backend/manage.py migrate
.\.venv\Scripts\python.exe backend/manage.py runserver
~~~

La commande `check_r2` vérifie l’accès au bucket sans afficher les clés. Si aucune variable R2 n’est renseignée, le stockage local est utilisé; si la configuration est partielle, Django s’arrête avec la liste des variables manquantes plutôt que d’enregistrer les fichiers au mauvais endroit.

Les fichiers sont rangés sous releases/<produit>/<édition>/<plateforme>/<version>/. Tous les types de produits utilisent le bucket configuré. Les fichiers locaux existants ne sont pas transférés automatiquement lors du passage à R2.

### Utilisation

Dans l’administration Django, ouvrir **Fichiers et versions**, puis ajouter une version et sélectionner le fichier. Le téléchargement depuis la bibliothèque des acheteurs reste à relier au parcours de commande réel. Le champ Publié décrit l’état de la version dans l’administration.

Les fichiers passent actuellement par Django lors de l’envoi depuis le formulaire. Pour de très gros jeux, un envoi direct multipart vers R2 et une configuration adaptée de l’hébergement seront nécessaires.

## Profils et commentaires

Depuis **Mon compte**, un joueur connecté peut modifier son nom et remplacer sa photo de profil. Les photos sont redimensionnées en WebP, avec une limite de 3 Mo à l’envoi. Si R2 est configuré, elles utilisent le bucket du projet sous le préfixe avatars/. Sinon elles sont conservées dans backend/public_media.

Les fiches de jeux affichent les commentaires. Un joueur connecté peut publier, modifier ou supprimer son commentaire. Un commentaire est associé à chaque couple joueur/jeu. Le dashboard Django permet de masquer les commentaires via **Commentaires**.

Après mise à jour, lancer les commandes dans le terminal où DATABASE_URL et les paramètres R2 sont définis.

~~~powershell
python -m pip install -r backend/requirements.txt
python backend/manage.py migrate
python backend/manage.py runserver
~~~

Relancer aussi Next.js avec npm run dev. En production, les médias locaux doivent être servis par l’hébergement si R2 est absent.

## Couvertures et fichiers R2 existants

Après la migration, dans **Catalogue → Modifier un produit**, envoyer une image de couverture ou renseigner sa clé dans **Image déjà dans R2**. Utiliser la clé exacte sans le nom du bucket.

Dans **Fichiers et versions**, choisir une édition puis renseigner **Fichier déjà dans R2** si le ZIP existe déjà. Django vérifie sa présence dans le bucket configuré lors de l’enregistrement. Aucun nouvel envoi n’est nécessaire. Une démo publiée propose le téléchargement dans la boutique. Les téléchargements des versions complètes après achat restent à intégrer.

## Bibliothèque synchronisée

Les acquisitions gratuites effectuées avec un compte sont enregistrées dans les possessions Django (table store_entitlement). La bibliothèque se recharge depuis le compte sur chaque appareil. Les téléchargements gratuits sans connexion restent disponibles mais ne sont pas ajoutés à un compte.

Les possessions peuvent aussi être attribuées dans l’administration Django. La simulation de panier ne crée aucune possession. Les commandes payantes et leurs téléchargements seront reliés à la validation des paiements SASPay.

## Commandes et téléchargements des produits possédés

Un joueur connecté peut créer une commande depuis son panier. Elle est enregistrée en attente avec les prix du catalogue Django. L’historique est accessible depuis **Commandes** dans la boutique, avec le détail des produits et le statut.

En attendant SASPay, un administrateur peut sélectionner une commande dans **Commandes** et utiliser **Confirmer un paiement reçu hors ligne et attribuer les produits** uniquement après réception effective du paiement. Cette action attribue les possessions et rend disponibles les versions complètes publiées via R2.

Aucun paiement n’est exécuté par ce parcours. Les téléchargements des produits possédés nécessitent R2. Les commandes et possessions utilisent les tables existantes.

## Navigation et tableau de bord

La boutique propose des filtres par catégorie et prix ainsi qu’un tri par nom ou prix. La bibliothèque présente les produits attribués au compte. Le tableau de bord Django affiche les possessions et les commentaires récents, avec des liens vers leur gestion. La liste des commandes permet de filtrer par état et date et de rechercher un client ou un produit.
