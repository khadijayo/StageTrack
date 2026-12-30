# Diagramme de cas d'utilisation

Ce diagramme présente les principales fonctions du MVP selon les trois rôles présents dans l'application.

```mermaid
flowchart LR
    E[Étudiant]
    C[Entreprise]
    U[Représentant universitaire]

    subgraph ST[StageTrack]
        UC1([Consulter les offres])
        UC2([Enregistrer une offre])
        UC3([Déposer une candidature])
        UC4([Consulter ses candidatures])
        UC5([Retirer une candidature])
        UC6([Consulter les candidats])
        UC7([Modifier le statut d'une candidature])
        UC8([Publier une offre])
        UC9([Recommander une offre])
        UC10([Valider ou refuser une demande de validation])
        UC11([Republier une offre ouverte])
        UC12([Consulter les stages avec consentement])
    end

    E --> UC1
    E --> UC2
    E --> UC3
    E --> UC4
    E --> UC5

    C --> UC6
    C --> UC7
    C --> UC8

    U --> UC9
    U --> UC10
    U --> UC11
    U --> UC12
```

*Remarque : Mermaid ne possède pas de notation UML native dédiée aux cas d'utilisation. Le diagramme ci-dessus utilise un flowchart pour représenter les acteurs et les fonctions du système.*