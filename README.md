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

## État des intégrations

Le panier, les favoris et les acquisitions simulées sont conservés dans le navigateur. Ils ne constituent pas des commandes réelles enregistrées dans Django. Le mini-jeu est un prototype générique destiné à illustrer le bouton de test. Aucun fichier de jeu ou d’asset commercial n’est fourni.

La double authentification et le paiement réel SASPay restent à intégrer. Plusieurs services portent le nom SASPay. Il faut confirmer le prestataire retenu et disposer de son accès marchand et de sa documentation contractuelle. Le paiement de démonstration ne contacte aucun prestataire. Le modèle de données Django prépare les entités de commande et de possession.

Documentation consultée pour SasaPay Kenya, à confirmer selon le prestataire choisi https://docs.sasapay.app/docs/getting-started?country=ke

## Vérifications

~~~powershell
python backend/manage.py test store
python backend/manage.py check
npm run build
~~~

Les couvertures vectorielles sont générées localement par generate_art.py. Les données initiales se trouvent dans frontend/lib/catalog.json.
"# melen-studio" 
