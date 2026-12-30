# Diagramme d'activité — Vérification d'une candidature

Ce diagramme décrit les vérifications réalisées avant l'enregistrement d'une candidature.

```mermaid
flowchart TD
    A([Début]) --> B[Étudiant envoie le formulaire]
    B --> C{Offre trouvée ?}
    C -- Non --> X1[Retourner une erreur 404]
    C -- Oui --> D{Offre publiée et date limite non dépassée ?}
    D -- Non --> X2[Refuser la candidature]
    D -- Oui --> E{Candidature déjà existante ?}
    E -- Oui --> X3[Signaler une candidature déjà déposée]
    E -- Non --> F{Documents obligatoires présents ?}
    F -- Non --> X4[Indiquer les documents manquants]
    F -- Oui --> G[Créer la candidature]
    G --> H[Créer l'entrée dans l'historique]
    H --> I[Créer une notification pour l'entreprise]
    I --> J([Fin : candidature enregistrée])

    X1 --> K([Fin : échec])
    X2 --> K
    X3 --> K
    X4 --> K
```
