# LinkedIn project description

**DocuMind | Assistant documentaire multilingue avec RAG**

J’ai développé DocuMind, une application locale permettant d’interroger plusieurs PDF en français, en anglais et en arabe. Elle extrait et segmente le texte, génère des embeddings multilingues, puis recherche les passages pertinents dans PostgreSQL via PGlite et pgvector. Un modèle Qwen 2.5 exécuté avec Ollama rédige la réponse à partir des passages retrouvés. L’interface React affiche les extraits sources et les numéros de page pour permettre leur vérification.

Stack technique — React, TypeScript, FastAPI, Python, Sentence Transformers, PGlite, pgvector, Ollama.

Le projet fonctionne en local. Le code et les instructions de démarrage sont disponibles dans le dépôt GitHub.

# CV bullet

**DocuMind — Assistant documentaire multilingue RAG** | React, TypeScript, FastAPI, Python, PGlite/pgvector, Ollama

- Conception d’un pipeline d’extraction PDF, de segmentation et d’embeddings multilingues pour la recherche sémantique dans plusieurs documents.
- Intégration d’un LLM local avec réponses appuyées par des citations de pages et vérification des extraits sources.
