# TP Cloud Computing - Comparaison AWS Lambda vs Azure Functions

## Architecture mise en place

Ce projet implémente la même architecture serverless sur deux plateformes : **AWS Lambda** et **Azure Functions**.

### Workflow commun
```
JSON Input → Function 1 (Upload) → Storage → Function 2 (Process) → Database
```

### AWS Lambda (LocalStack)
```
Payload JSON
    ↓
upload-function (Python)
    ↓
S3 Bucket (mon-bucket-tp)
    ↓ Event: ObjectCreated
process-function (Python)
    ↓
DynamoDB (tp-results)
```

### Azure Functions (Azurite)
```
Payload JSON
    ↓
httpTrigger2 (Node.js)
    ↓
Blob Storage (uploads)
    ↓ Binding: BlobTrigger
storageBlobTrigger1 (Node.js)
    ↓
Table Storage (blobprocessing)
```

## Rôle de chaque fonction

### AWS
- **upload-function** : Reçoit un JSON `{name, content}` et crée un fichier dans S3
- **process-function** : Déclenchée par S3, lit le fichier et enregistre les métadonnées dans DynamoDB

### Azure
- **httpTrigger2** : Reçoit un JSON `{nom, contenu}` via HTTP POST et upload dans Blob Storage
- **storageBlobTrigger1** : Déclenchée automatiquement, extrait les métadonnées et les stocke dans Table Storage

## Procédure de lancement en local

### AWS (LocalStack)
```bash
# Démarrer LocalStack
docker run -d --name localstack -p 4566:4566 localstack/localstack

# Créer les ressources
aws --endpoint-url=http://localhost:4566 s3 mb s3://mon-bucket-tp
aws --endpoint-url=http://localhost:4566 dynamodb create-table \
  --table-name tp-results \
  --attribute-definitions AttributeName=id,AttributeType=S \
  --key-schema AttributeName=id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST

# Déployer les fonctions (voir AWS/README.md)
```

### Azure (Azurite)
```bash
cd AZURE
npm install
func start  # Azurite démarre automatiquement
```

---

## Analyse Comparative

### 1. Modèle de triggers

**AWS Lambda** : Configuration **explicite et impérative**
- Les triggers S3 → Lambda se configurent séparément via AWS CLI
- Nécessite de créer une notification S3, donner des permissions Lambda, et configurer l'event source mapping
- Parsing manuel de l'événement : `event['Records'][0]['s3']['bucket']['name']`
- Séparation claire code/infrastructure

**Azure Functions** : **Bindings déclaratifs** intégrés au code
- Configuration directement dans le handler : `app.storageBlob('trigger', { path: 'uploads/{name}' })`
- Le blob est automatiquement injecté comme paramètre de fonction
- Runtime Azure gère la détection et propagation des événements
- "Convention over configuration"

**Verdict** : Azure simplifie drastiquement la configuration trigger, AWS offre plus de contrôle granulaire.

---

### 2. Developer Experience

| Critère | AWS (LocalStack) | Azure (Azurite) |
|---------|------------------|-----------------|
| **Temps de setup** | 30-45 min | 10-15 min |
| **Outillage** | AWS CLI obligatoire, LocalStack Pro payant | Extension VS Code gratuite, `func` CLI intégré |
| **Debug local** | Logs uniquement (`print`) | Breakpoints VS Code natifs |
| **Hot reload** | ❌ (repackaging .zip requis) | ✅ Automatique |
| **Clarté des logs** | Verbeux, format AWS standard | Lisibles, timestamps clairs |
| **Courbe apprentissage** | Moyenne-élevée (IAM, boto3, DynamoDB) | Faible-moyenne (bindings simples) |

**Verdict** : Azure offre une **expérience développeur significativement supérieure** pour le développement local.

---

### 3. Configuration

**AWS Lambda** : Approche **Infrastructure as Code**
- Création manuelle de chaque ressource (S3, DynamoDB, IAM, Lambda, Event mapping)
- ~8-10 commandes AWS CLI pour setup complet
- Configuration client explicite dans chaque fichier Python :
  ```python
  s3_client = boto3.client('s3', endpoint_url='http://...', 
                           aws_access_key_id='test', ...)
  ```
- Séparation infrastructure/code

**Azure Functions** : Approche **Code-first**
- Bindings déclarés dans le code
- Connection string unique : `process.env.AzureWebJobsStorage`
- Ressources créées automatiquement : `await containerClient.createIfNotExists()`
- 3 fichiers de config (`package.json`, `host.json`, `local.settings.json`)
- Configuration colocalisée avec le code

**Verdict** : Azure réduit le boilerplate (~70% moins de configuration), AWS favorise la séparation des responsabilités.

---

### 4. Émulateurs locaux

| Aspect | LocalStack | Azurite |
|--------|-----------|---------|
| **Installation** | Docker obligatoire (~500MB-1GB RAM) | npm, VS Code extension, ou Docker (~50-100MB) |
| **Services émulés** | 80+ services AWS (S3, Lambda, DynamoDB, SQS...) | Storage uniquement (Blob, Queue, Table) |
| **Fidélité** | Bonne mais limitations IAM, cold starts non simulés | Très fidèle, API identique à production |
| **Performance** | Plus lent (overhead Docker, ~100-500ms) | Rapide (natif Node.js, ~10-50ms) |
| **Persistence** | Éphémère par défaut (volumes à configurer) | Automatique (fichiers locaux) |
| **Coût** | Community gratuite, Pro $45/mois pour features complètes | 100% gratuit et open-source |
| **Limitations rencontrées** | Event format parfois différent, IAM simplifié, networking complexe | Pas de throttling, pas de geo-replication (impact minimal) |

**Verdict** : **Azurite** est plus léger, fidèle, gratuit et simple. **LocalStack** offre une couverture plus large mais nécessite plus de ressources.

---

### 5. Portabilité

**Constat : Aucune des deux plateformes n'est portable**

**Lock-in identique pour les deux** :
- Code d'interaction storage complètement spécifique (boto3 vs @azure/storage-blob)
- Triggers non abstraites (S3 Events vs Bindings Azure)
- Base de données différente (DynamoDB vs Table Storage)
- Configuration et déploiement incompatibles

**Code réutilisable en cas de migration** : ~30% seulement
- ✅ Logique métier pure (validation, transformation)
- ✅ Tests unitaires de la logique
- ✅ Schémas de données (JSON)
- ❌ Tout le reste : SDK calls, triggers, infrastructure, configuration

**Migration AWS → Azure ou inverse** : ~80-90% de réécriture nécessaire

**Stratégie recommandée** :
1. Accepter le lock-in (c'est le prix du serverless)
2. Extraire la logique métier dans des modules séparés
3. Choisir la plateforme adaptée au contexte actuel
4. Ne pas sur-optimiser pour une portabilité hypothétique

---

## Conclusion

| Critère | Gagnant |
|---------|---------|
| Modèle de triggers | 🏆 Azure (simplicité) |
| Developer Experience | 🏆 Azure (7/7) |
| Configuration | 🏆 Azure (moins de boilerplate) |
| Émulateurs locaux | 🏆 Azurite (léger, gratuit, fidèle) |
| Portabilité | ⚖️ Égalité (aucune des deux) |

**Pour ce projet académique** : Azure Functions est optimal (setup rapide, debug facile, émulateur gratuit)

**Pour la production** : Choisir selon l'écosystème existant de l'entreprise. Azure excelle pour la DX, AWS pour l'étendue des services disponibles.
