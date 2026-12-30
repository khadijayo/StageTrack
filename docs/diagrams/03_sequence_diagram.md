# Diagramme de séquence — Dépôt d'une candidature

Le scénario montre le dépôt d'une candidature par un étudiant et les principaux contrôles effectués par l'API.

```mermaid
sequenceDiagram
    actor Etudiant
    participant Frontend
    participant API as Backend Django REST
    participant DB as PostgreSQL

    Etudiant->>Frontend: Remplit le formulaire et envoie
    Frontend->>API: POST /api/v1/opportunities/{id}/apply/
    API->>API: Vérifie le rôle étudiant
    API->>DB: Recherche l'offre
    DB-->>API: Offre trouvée ou absente

    alt Offre introuvable
        API-->>Frontend: Erreur 404
    else Offre trouvée
        API->>API: Vérifie publication et date limite
        alt Offre non publiée ou délai dépassé
            API-->>Frontend: Erreur de validation
        else Offre ouverte
            API->>DB: Vérifie candidature déjà existante
            DB-->>API: Résultat de la recherche
            alt Candidature déjà déposée
                API-->>Frontend: Erreur candidature existante
            else Nouvelle candidature
                API->>API: Vérifie les documents obligatoires
                alt Document obligatoire manquant
                    API-->>Frontend: Erreur document manquant
                else Dossier complet
                    API->>DB: Crée la candidature et son historique
                    Note over API,DB: Transaction et contrainte unique étudiant + offre
                    DB-->>API: Candidature enregistrée
                    API->>DB: Crée une notification pour l'entreprise
                    DB-->>API: Notification enregistrée
                    API-->>Frontend: Réponse 201 Created
                    Frontend-->>Etudiant: Affiche la confirmation
                end
            end
        end
    end
```

*La route correspond à `opportunities/<int:pk>/apply/` dans le backend fourni.*