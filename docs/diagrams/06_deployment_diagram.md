# Diagramme de déploiement et composants

Ce diagramme représente l'architecture de déploiement de StageTrack. Le frontend est hébergé sur Vercel, tandis que le backend Django et la base de données PostgreSQL sont hébergés sur Render.

```mermaid
flowchart TB
    U["Utilisateur<br/>Navigateur web"]

    subgraph V["Vercel"]
        FE["Frontend<br/>React 19 + Vite"]
    end

    subgraph R["Render"]
        BE["Backend<br/>Django 5.2 + DRF"]
        G["Gunicorn<br/>Serveur de production"]
        W["WhiteNoise<br/>Gestion des fichiers statiques"]
        DB[("PostgreSQL<br/>Base de données")]
        ENV["Variables d'environnement<br/>Configuration de production"]
    end

    DOC["Swagger UI<br/>/api/docs/"]
    API["API REST<br/>https://stagetrack-backend.onrender.com"]

    U -->|HTTPS| FE
    FE -->|HTTPS / REST JSON| API
    API --> G
    G --> BE
    BE -->|Requêtes SQL| DB
    BE --> W
    ENV -.-> BE
    ENV -.-> G
    U -.->|HTTPS| DOC
    DOC --> API
```