# Journal des décisions d'architecture (ADR)

## ADR-01 — Gestion des candidatures et prévention des doublons

**Contexte.** Un étudiant ne doit déposer qu'une seule candidature pour une même offre. La candidature suit plusieurs statuts, et les changements doivent respecter un ordre métier.

**Options étudiées.** Contrôler les doublons uniquement dans l'interface ; effectuer le contrôle dans l'API ; ajouter aussi une contrainte au niveau de la base de données.

**Décision.** Le backend vérifie l'existence d'une candidature avant sa création et PostgreSQL applique une contrainte unique sur le couple étudiant/offre. Les statuts sont stockés dans le champ `Application.status`. Les changements sont limités par une liste de transitions autorisées dans l'API et enregistrés dans `ApplicationStatusHistory`.

**Justification.** Le contrôle dans l'interface améliore l'expérience, mais ne suffit pas en cas de requêtes simultanées. La contrainte unique protège les données. L'historique permet de retrouver les changements de statut.

## ADR-02 — Données, performances et intégrations externes

**Contexte.** Les offres sont filtrées selon leur statut et leur date limite ; les candidatures sont consultées par offre et par statut. Les fichiers fournis ne montrent pas d'intégration obligatoire à une API externe ni de stratégie de cache déjà implémentée.

**Options étudiées.** Ajouter un cache dès le MVP ; utiliser les index de la base de données ; intégrer une API externe pour enrichir les données.

**Décision.** Le MVP s'appuie d'abord sur PostgreSQL et les index déclarés dans les modèles, notamment sur le statut et la date limite des offres, ainsi que sur l'offre et le statut des candidatures. Aucune API externe ni aucun cache ne sont déclarés dans la version actuelle du backend.

**Justification.** Cela évite d'ajouter une dépendance externe non nécessaire au périmètre actuel. Si une API externe est ajoutée plus tard, l'équipe devra définir un délai d'attente, une gestion d'erreur et éventuellement un cache avant sa mise en production.

## ADR-03 — Sécurité et déploiement

**Contexte.** Le système distingue les étudiants, les entreprises et les représentants universitaires. Les fournisseurs d'hébergement de production ne sont pas précisés dans le dépôt fourni.

**Options étudiées.** Donner les mêmes droits à tous les utilisateurs ; contrôler les rôles dans l'API ; ajouter des contrôles liés à la propriété des ressources.

**Décision.** Le backend utilise des permissions par rôle (étudiant, entreprise, représentant universitaire). Les représentants universitaires doivent également être vérifiés pour accéder aux fonctions réservées. Les vues limitent les données à l'utilisateur ou à l'organisation concernée. Le déploiement est représenté de manière générique tant que les fournisseurs ne sont pas choisis.

**Justification.** Les permissions côté serveur protègent les opérations même si l'interface est contournée. Le choix final de l'hébergement devra tenir compte des limites de l'offre gratuite, notamment le stockage, la disponibilité, les ressources et les connexions à PostgreSQL.