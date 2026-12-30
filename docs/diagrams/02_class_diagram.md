# Diagramme de classes

Le diagramme se concentre sur les classes principales liées aux comptes, aux offres et aux candidatures.

```mermaid
classDiagram
    class User {
        +int id
        +string email
        +string role
    }

    class StudentProfile {
        +int id
        +string phone
        +string city
        +string visibility
    }

    class CompanyProfile {
        +int id
        +string name
        +string website
        +boolean verified
    }

    class UniversityProfile {
        +int id
        +string name
        +string website
        +boolean verified
    }

    class Opportunity {
        +int id
        +string title
        +string opportunity_type
        +string status
        +datetime application_deadline
        +boolean is_open
    }

    class Application {
        +int id
        +string status
        +text cover_letter
        +datetime submitted_at
        +datetime updated_at
    }

    class ApplicationDocument {
        +int id
        +string label
        +file file
        +datetime uploaded_at
    }

    class ApplicationStatusHistory {
        +int id
        +string previous_status
        +string new_status
        +datetime changed_at
        +string note
    }

    class SavedOpportunity {
        +int id
        +datetime saved_at
    }

    User "1" --> "0..1" StudentProfile : possède
    User "1" --> "0..1" CompanyProfile : possède
    User "1" --> "0..1" UniversityProfile : représente
    CompanyProfile "1" --> "0..*" Opportunity : publie
    StudentProfile "1" --> "0..*" Application : dépose
    Opportunity "1" --> "0..*" Application : reçoit
    Application "1" --> "0..*" ApplicationDocument : contient
    Application "1" --> "0..*" ApplicationStatusHistory : historique
    StudentProfile "1" --> "0..*" SavedOpportunity : enregistre
    Opportunity "1" --> "0..*" SavedOpportunity : est enregistrée
```

Les associations représentent les clés étrangères et les relations définies dans les modèles Django. Une contrainte unique empêche un étudiant de déposer deux candidatures pour la même offre.