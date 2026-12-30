# Diagramme d'états-transitions — Candidature


```mermaid
stateDiagram-v2
    [*] --> SUBMITTED : Dépôt de candidature

    SUBMITTED --> UNDER_REVIEW : Entreprise commence l'étude
    SUBMITTED --> WITHDRAWN : Étudiant retire sa candidature

    UNDER_REVIEW --> SHORTLISTED : Entreprise présélectionne
    UNDER_REVIEW --> INTERVIEW : Entreprise propose un entretien
    UNDER_REVIEW --> ACCEPTED : Entreprise accepte
    UNDER_REVIEW --> REJECTED : Entreprise refuse
    UNDER_REVIEW --> WITHDRAWN : Étudiant retire sa candidature

    SHORTLISTED --> INTERVIEW : Entreprise propose un entretien
    SHORTLISTED --> ACCEPTED : Entreprise accepte
    SHORTLISTED --> REJECTED : Entreprise refuse
    SHORTLISTED --> WITHDRAWN : Étudiant retire sa candidature

    INTERVIEW --> ACCEPTED : Entreprise accepte
    INTERVIEW --> REJECTED : Entreprise refuse
    INTERVIEW --> WITHDRAWN : Étudiant retire sa candidature

    ACCEPTED --> [*]
    REJECTED --> [*]
    WITHDRAWN --> [*]
```

Les états `ACCEPTED`, `REJECTED` et `WITHDRAWN` sont finaux. Toute transition non dessinée est interdite par les règles du backend. Le retrait est effectué par l'étudiant ; les autres changements sont effectués par l'entreprise propriétaire de l'offre.