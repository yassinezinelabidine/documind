# DocuMind

Guide utilisateur et technique · Version 0.4.0 · Yassine Zinelabidine

## Trouver une réponse dans ses PDF

DocuMind permet de retrouver un passage dans un ou plusieurs PDF, puis de poser une question à un modèle qui tourne sur le PC. La réponse est accompagnée d’un extrait et du numéro de page pour revenir au document d’origine.

![Réponse et citation dans DocuMind](answer.png)

### Un premier essai en deux minutes

Sur une installation prête, ouvre **Start.cmd**, puis **Add PDF**. Choisis **examples/Atlas.pdf** et clique sur **Save to library**. Sélectionne **Ask AI** et demande « À quelle heure et dans quelle salle commence l’atelier de robotique ? »

La réponse attendue est **14 h 30, salle Jasmin, page 2**. Clique sur la citation pour vérifier les deux lignes du programme. Sans Ollama, choisis **Search** pour retrouver le passage directement.

### Repères

Installation p. 2 · Utilisation p. 3 · Architecture p. 4 · API p. 5 · Exemples p. 6 · Tests p. 7 · Maintenance p. 8 · Présentation p. 9

[Dépôt GitHub et code source](https://github.com/yassinezinelabidine/documind)

## Installer et démarrer

### Préparer Windows

Utilise Python 3.12, Node.js avec npm et, pour la génération, Ollama. La configuration de développement utilise Python 3.12.16 et Node.js 24.21.0. Prévois une connexion pour télécharger les dépendances et les poids des modèles. L’application utilise le processeur pour MiniLM.

Télécharge le ZIP du dépôt et extrais-le dans un dossier accessible en écriture, ou utilise Git. Dans PowerShell, exécute les deux premières commandes uniquement pour un nouveau clone.

```powershell
git clone https://github.com/yassinezinelabidine/documind.git
cd documind
.\Setup.cmd
```

**Setup.cmd** prépare l’environnement .venv, installe les dépendances Python et Node, compile React, télécharge MiniLM et vérifie la base. Ferme toute instance de DocuMind avant de relancer ce script. npm ci réinstalle les dépendances locales à partir du fichier de verrouillage.

### Activer les réponses générées

Ouvre Ollama, puis lance le script suivant dans le dossier du projet. Il récupère Qwen 2.5 3B et vérifie une réponse avec la citation du code fictif SKY42. Cette étape est facultative pour la recherche.

```powershell
.\setup_ollama.cmd
```

### Utilisation quotidienne

```powershell
.\Start.cmd
```

Garde la console ouverte. Si le navigateur ne démarre pas, va sur [l’application locale](http://127.0.0.1:8765/). Pour arrêter le serveur, reviens dans la console et utilise **Ctrl+C**. Fermer l’onglet laisse le serveur actif.

Si le dossier contient déjà une installation fonctionnelle, commence directement par Start.cmd. Après une mise à jour des dépendances, relance Setup.cmd. Après une modification de l’interface, lance npm.cmd run build puis recharge la page.

## Utiliser la bibliothèque

### Ajouter ou réindexer un PDF

Choisis **Add PDF**, puis vérifie l’aperçu. **Save to library** lance l’extraction et l’indexation. Le document apparaît dans la colonne de gauche avec le nombre de passages. Un PDF doit contenir du texte sélectionnable, être déverrouillé et respecter les limites de 80 pages et 10 Mio.

Pour remplacer l’ancien index ligne par ligne, ouvre à nouveau **Add PDF**, sélectionne exactement le même fichier et clique sur **Re-index PDF**. Le texte et les vecteurs sont remplacés sous le même identifiant. Une modification du contenu binaire crée un autre document, même si le nom reste identique.

### Choisir la portée et le mode

Sélectionne un fichier pour limiter les résultats à ce document. **All documents** interroge la bibliothèque entière. La portée de chaque question reste affichée dans la conversation.

- **Search** renvoie jusqu’à trois passages par proximité de sens. Un résultat peut être éloigné de la question si aucun texte ne contient le fait recherché.
- **Ask AI** demande à Qwen une réponse fondée sur ces passages. En cas d’échec, lis le message et les passages proposés. Une proposition de recherche ne constitue pas une réponse confirmée.
- **Classic search** ouvre /classic pour rechercher des mots dans un PDF sans l’ajouter à la bibliothèque.

### Vérifier une source

Clique sur une citation. Si l’onglet a été rechargé, utilise **Open original PDF** et sélectionne le PDF inchangé. Le navigateur compare son empreinte à celle du document indexé. La page indiquée correspond à l’ordre physique des pages et peut différer du numéro imprimé.

### Poser une nouvelle question

Écris une question autonome de 500 caractères au maximum, puis appuie sur **Entrée**. **Maj+Entrée** ajoute une ligne. Le modèle a également une limite de jetons. Remplace « Et la salle ? » par « Dans quelle salle se tient l’atelier de robotique ? ». **New chat** efface les échanges affichés et conserve les documents.

## Comprendre le fonctionnement

La génération augmentée par recherche (RAG) consiste à retrouver des extraits utiles avant de les transmettre au modèle de langage. Ajouter un PDF modifie l’index local. Les poids des modèles restent inchangés.

### 1. Du PDF aux passages

L’interface React et TypeScript envoie le fichier à FastAPI. Dans engine.py, pypdf extrait le texte page par page. Dans embed_pdf.py, les lignes sont regroupées en fenêtres de 100 mots au maximum, avec un chevauchement maximal de 20 mots sur la même page.

Le tokenizer compte aussi les jetons spéciaux. Le découpage raccourcit la fenêtre si elle dépasse la capacité de MiniLM. Une page vide conserve sa position dans le PDF. Deux pages distinctes ne sont jamais fusionnées.

### 2. Des passages à la base

Le modèle sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 transforme chaque passage en un vecteur normalisé de 384 valeurs. config.py centralise les noms des modèles. library_cli.py prépare les lignes et appelle database.mjs via Node.js.

PGlite exécute PostgreSQL localement avec pgvector. La table documents conserve l’identifiant SHA-256 du fichier, son nom, le modèle et la date de création. La table passages conserve l’identifiant, la position, la page, le texte et le vecteur. Une transaction remplace les passages d’un fichier déjà connu.

### 3. De la question à la citation

La question est encodée avec le même modèle. La recherche trie les passages par distance cosinus, avec un filtre facultatif sur le document. Le score est égal à 1 moins cette distance. Il mesure une proximité sémantique et ne donne pas la probabilité que la réponse soit vraie.

rag.py envoie jusqu’à trois extraits à qwen2.5:3b via Ollama sur le port 11434. Pydantic valide la structure de la réponse. Chaque citation doit contenir au moins 10 caractères après retrait des espaces extérieurs et apparaître dans le passage indiqué. Une seule citation invalide suffit pour écarter la réponse.

**Limite essentielle.** Une citation exacte peut être mal interprétée. Vérifie les informations importantes dans le PDF, surtout pour les tableaux ou les mises en page à plusieurs colonnes.

## Référence de l’API

L’adresse de base est **http://127.0.0.1:8765**. Le serveur propose [Swagger UI](http://127.0.0.1:8765/docs) et [le schéma OpenAPI](http://127.0.0.1:8765/openapi.json). Les routes de l’interface sont / et /classic.

Toutes les requêtes POST doivent inclure **X-DocuMind: local**, une longueur de corps connue et le bon type de contenu. La limite de 10 Mio s’applique aussi au JSON. Pour les PDF, envoie directement les octets avec application/pdf. Pour les questions, utilise application/json.

### État et documents

- **GET /health** renvoie status et version. Cette route confirme que l’API répond. Vérifie séparément la base et les modèles.
- **POST /extract** reçoit un PDF et renvoie un tableau de chaînes, une par page. Aucun enregistrement en bibliothèque.
- **POST /library?name=Atlas.pdf** reçoit un PDF et renvoie le nombre de passages enregistrés. Le nom est limité à 255 caractères.
- **GET /library** liste les documents du plus récent au plus ancien. Chaque élément contient id, name et passages.

### Recherche et génération

- **POST /search** reçoit pages et question. Il renvoie jusqu’à trois objets avec page et text, classés par mots-clés.
- **POST /search/semantic** prend les mêmes champs et ajoute un score de similarité à chaque résultat. Les pages sont fournies dans la requête.
- **POST /library/search** reçoit question et, si nécessaire, document_id. Les résultats contiennent id, name, page, content et score.
- **POST /library/ask** utilise le même corps. La réponse comprend answer, sources et notice. Quand answer vaut null, consulte notice et les extraits retournés, même si le statut HTTP est 200.

### Paramètres

Le champ pages accepte de 1 à 80 chaînes. Une question contient de 1 à 500 caractères. Pour interroger un seul fichier, reprends l’identifiant de 64 caractères hexadécimaux minuscules fourni par GET /library. Omettre document_id ou envoyer null sélectionne toute la bibliothèque.

## Essayer l’API avec PowerShell

Exécute ces commandes dans une seconde console depuis la racine du projet, avec DocuMind démarré. Cet exemple ajoute Atlas à ta bibliothèque courante. Le script de test de la page suivante utilise une base isolée.

### 1. Vérifier le serveur et ajouter le programme

```powershell
$base = 'http://127.0.0.1:8765'
$headers = @{ 'X-DocuMind' = 'local' }
Invoke-RestMethod "$base/health"
$pdf = (Resolve-Path '.\examples\Atlas.pdf').Path
Invoke-RestMethod "$base/library?name=Atlas.pdf" -Method Post `
  -Headers $headers -InFile $pdf -ContentType 'application/pdf'
$docs = Invoke-RestMethod "$base/library"
$docs | Format-Table name, passages, id
```

### 2. Interroger ce fichier

Le calcul d’empreinte permet de viser le bon fichier même si deux documents ont le même nom.

```powershell
$id = (Get-FileHash $pdf -Algorithm SHA256).Hash.ToLowerInvariant()
$json = @{
  question = "Dans quelle salle commence l'atelier de robotique ?"
  document_id = $id
} | ConvertTo-Json
$params = @{
  Method = 'Post'
  Headers = $headers
  ContentType = 'application/json'
  Body = [Text.Encoding]::UTF8.GetBytes($json)
}
Invoke-RestMethod "$base/library/search" @params
$result = Invoke-RestMethod "$base/library/ask" @params
$result.answer
$result.notice
$result.sources | Format-Table name, page, content -Wrap
```

### 3. Lire les résultats

Le passage de la page 2 mentionne la salle Jasmin. La formulation peut varier. Pour examiner le texte complet, compare le champ content de la recherche à celui de la citation. La génération ne renvoie que l’extrait cité en cas de succès.

## Vérifier la version

### Tests rapides

Exécute les commandes depuis la racine du dépôt. Arrête le serveur avant le test Node si tu utilises la même bibliothèque.

```powershell
.\.venv\Scripts\python.exe -m unittest -v
npm.cmd run build
npm.cmd test
```

Les tests Python couvrent les requêtes, la validation, le découpage, la recherche par mots et les citations. Le test Node écrit des vecteurs synthétiques, ferme puis rouvre la base, vérifie le classement et retire le document de test. La compilation avec esbuild ne vérifie pas tous les types TypeScript.

### Test d’intégration reproductible

```powershell
.\.venv\Scripts\python.exe -X utf8 verify_demo.py
.\.venv\Scripts\python.exe -X utf8 verify_demo.py --ask
```

La première commande exerce l’API dans une bibliothèque temporaire avec les vrais modèles d’embedding et pgvector. Elle enregistre deux fois Atlas et vérifie qu’il reste un document de trois passages. La seconde commande répète ce test et ajoute une requête à Ollama.

### Critères de réussite pour Atlas

- **Français** — « À quelle heure et dans quelle salle commence l’atelier de robotique ? » La page 2 doit arriver en tête.
- **Anglais** — « What time does the robotics workshop start? » La recherche doit retrouver le passage français avec l’horaire.
- **Arabe** — La troisième question du script demande dans quelle salle se tient l’atelier. La recherche doit classer la même page en premier.
- **Réponse générée** — Vérifie manuellement les deux informations, 14 h 30 et salle Jasmin, puis ouvre la page 2. Le script contrôle la présence d’une citation de cette page.
- **Information absente** — Demande « Quel est le prix du billet ? ». Le programme ne donne aucun tarif. Toute somme proposée constitue une erreur à signaler.

Ce scénario contrôle un document précis. Il ne fournit ni taux de précision général ni garantie contre les réponses inventées.

## Maintenance et dépannage

### Protéger la bibliothèque

Le dossier .documind-db contient les noms, les textes extraits et les vecteurs. Il est ignoré par Git. Préserve-le comme les PDF eux-mêmes. Le serveur ne conserve pas le PDF original. Le navigateur en garde une référence temporaire pour l’aperçu.

Pour sauvegarder, ferme le serveur et copie le dossier complet dans un emplacement privé. Pour repartir de zéro sans perdre de données, utilise une autre base en définissant la variable ci-dessous dans une console neuve. Ferme cette console pour revenir à la configuration habituelle.

```powershell
$env:DOCUMIND_DB_DIR = Join-Path $env:LOCALAPPDATA 'DocuMind-Essai'
.\Start.cmd
```

### Diagnostiquer les erreurs

- **Le serveur ne démarre pas.** Vérifie la disponibilité du port 8765 et les commandes node -v et py -3.12 -V. Sur une nouvelle machine, installe les prérequis et exécute Setup.cmd.
- **400 ou 413.** Vérifie la taille, le nombre de pages, la présence de texte et l’absence de mot de passe. Applique un OCR aux scans avant de les importer.
- **403 ou 411.** Contrôle l’en-tête X-DocuMind et envoie un corps de taille connue sans encodage de transfert par blocs.
- **422.** Vérifie les noms des champs, l’identifiant et la longueur de la question. Raccourcis les questions qui dépassent la capacité du tokenizer.
- **503.** Pour le modèle, relance setup_embeddings.cmd. Pour la base, arrête le serveur, vérifie Node et lance setup_database.cmd. Après une installation incomplète, relance Setup.cmd.
- **Ollama indisponible ou trop lent.** Ouvre Ollama et vérifie avec ollama list que qwen2.5:3b est installé. Relance setup_ollama.cmd si nécessaire. Utilise Search pendant le diagnostic.

### Limites de déploiement

Garde le service sur 127.0.0.1. Il n’y a ni comptes ni séparation des utilisateurs. Un verrou sérialise les accès à la base dans le processus FastAPI. Chaque opération lance Node et ouvre PGlite. Évite plusieurs serveurs ou outils simultanés sur une même base.

## Présenter le projet

### Démonstration en 45 secondes

- **0 à 10 s** — Montre le programme Atlas et explique que la deuxième page contient l’heure et la salle sur deux lignes.
- **10 à 20 s** — Ajoute le PDF et montre les trois passages. Précise que les données restent sur le poste.
- **20 à 35 s** — Pose la question en français. Ouvre la citation pour comparer la réponse au document.
- **35 à 45 s** — Cherche le même renseignement en anglais ou en arabe avec Search. Indique que le modèle de recherche est multilingue.

Pour une présentation en direct, charge les modèles avant de commencer. Le temps de génération dépend de la machine. Dans une vidéo montée, indique si les temps de chargement ont été raccourcis.

### Décisions techniques à expliquer en entretien

**Pourquoi conserver la page ?** Elle donne un point de contrôle précis. Le découpage respecte chaque page, au prix d’une perte possible de contexte lorsqu’une phrase passe à la suivante.

**Pourquoi indexer des passages ?** Dans Atlas, l’heure est sur une ligne et la salle sur la suivante. Leur regroupement permet de récupérer les deux faits avec un seul vecteur.

**Pourquoi deux modèles ?** MiniLM rapproche la question des extraits pertinents. Qwen rédige une réponse à partir des extraits. On peut tester la recherche indépendamment et la conserver même si Ollama est arrêté.

**Que changer pour plusieurs utilisateurs ?** Ajouter authentification et autorisations par document, isoler les données, contrôler les ressources et remplacer les ouvertures répétées de PGlite par un service persistant. Évaluer ensuite la qualité sur un corpus annoté de questions et de pages attendues.

### Réutilisation

Le code de DocuMind est publié sous licence MIT. Consulte le fichier LICENSE du dépôt. Les modèles et les dépendances ont leurs propres licences.

[Code et guide à jour](https://github.com/yassinezinelabidine/documind)
