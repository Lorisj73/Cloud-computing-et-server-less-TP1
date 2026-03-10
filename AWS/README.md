# TP Serverless - AWS Lambda avec LocalStack

## 📋 Table des matières
- [Vue d'ensemble](#vue-densemble)
- [Architecture](#architecture)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Fonctions Lambda](#fonctions-lambda)
- [Déploiement](#déploiement)
- [Tests et validation](#tests-et-validation)
- [Commandes utiles](#commandes-utiles)
- [Structure du projet](#structure-du-projet)

## 🎯 Vue d'ensemble

Ce projet implémente une architecture serverless complète utilisant AWS Lambda, S3 et DynamoDB, le tout testé localement avec **LocalStack** via Docker.

### Workflow
```
JSON Input → Lambda (upload-function) → S3 → Lambda (process-function) → DynamoDB
```

1. **Lambda 1** : Reçoit un payload JSON et crée un fichier dans S3
2. **S3 Trigger** : Déclenche automatiquement la seconde Lambda lors de la création d'un objet
3. **Lambda 2** : Lit le fichier S3 et enregistre les métadonnées dans DynamoDB

## 🏗️ Architecture

```
┌─────────────────┐
│  Payload JSON   │
│  {name, content}│
└────────┬────────┘
         │
         ▼
┌─────────────────────────┐
│  upload-function        │
│  (Python + boto3)       │
│  - Reçoit JSON          │
│  - Écrit dans S3        │
└──────────┬──────────────┘
           │
           ▼
    ┌──────────────┐
    │   S3 Bucket  │
    │ mon-bucket-tp│
    └──────┬───────┘
           │ S3 Event: ObjectCreated:*
           ▼
┌─────────────────────────┐
│  process-function       │
│  (Python + boto3)       │
│  - Lit fichier S3       │
│  - Extrait métadonnées  │
│  - Écrit dans DynamoDB  │
└──────────┬──────────────┘
           │
           ▼
    ┌──────────────┐
    │  DynamoDB    │
    │  tp-results  │
    │  - id        │
    │  - fileName  │
    │  - fileSize  │
    │  - content   │
    │  - timestamp │
    └──────────────┘
```

## ✅ Prérequis

- **Docker** installé et en cours d'exécution
- **AWS CLI** v2 installé
- **PowerShell** (Windows) ou Bash (Linux/Mac)

## 🚀 Installation

### 1. Installation de LocalStack

```powershell
# Télécharger l'image LocalStack
docker pull localstack/localstack

# Démarrer LocalStack
docker run -d --name localstack `
  -p 4566:4566 `
  -p 4510-4559:4510-4559 `
  -e SERVICES=s3,dynamodb,lambda,apigateway,sqs,sns `
  -v /var/run/docker.sock:/var/run/docker.sock `
  localstack/localstack

# Vérifier que LocalStack fonctionne
docker ps | Select-String -Pattern "localstack"
```

### 2. Configuration AWS CLI

```powershell
# Configurer des credentials fictives pour LocalStack
aws configure set aws_access_key_id test
aws configure set aws_secret_access_key test
aws configure set region us-east-1

# Tester la connexion
aws --endpoint-url=http://localhost:4566 s3 ls
```

### 3. Création des ressources AWS

```powershell
# Créer un bucket S3
aws --endpoint-url=http://localhost:4566 s3 mb s3://mon-bucket-tp

# Créer une table DynamoDB
aws --endpoint-url=http://localhost:4566 dynamodb create-table `
  --table-name tp-results `
  --attribute-definitions AttributeName=id,AttributeType=S `
  --key-schema AttributeName=id,KeyType=HASH `
  --billing-mode PAY_PER_REQUEST
```

## 📦 Fonctions Lambda

### Lambda 1 : upload-function

**Fichier** : `lambda_upload.py`

**Rôle** : Reçoit un payload JSON et crée un fichier dans S3

**Variables d'environnement** :
- `BUCKET_NAME` : mon-bucket-tp

**Input** :
```json
{
  "name": "test.txt",
  "content": "Hello serverless"
}
```

**Output** :
```json
{
  "statusCode": 200,
  "body": {
    "message": "File test.txt uploaded successfully to mon-bucket-tp",
    "bucket": "mon-bucket-tp",
    "key": "test.txt"
  }
}
```

### Lambda 2 : process-function

**Fichier** : `lambda_s3_to_dynamodb.py`

**Rôle** : Déclenchée par S3, lit le fichier et enregistre les métadonnées dans DynamoDB

**Variables d'environnement** :
- `TABLE_NAME` : tp-results

**Trigger** : S3 Event `s3:ObjectCreated:*`

**Données enregistrées dans DynamoDB** :
- `id` : Clé primaire (bucket/filename)
- `fileName` : Nom du fichier
- `bucket` : Nom du bucket
- `fileSize` : Taille en octets
- `contentPreview` : Aperçu du contenu (1000 premiers caractères)
- `contentLength` : Longueur totale du contenu
- `timestamp` : Date/heure de traitement
- `eventTime` : Date/heure de l'événement S3

## 🔧 Déploiement

### 1. Packager les fonctions Lambda

```powershell
# Packager upload-function
Compress-Archive -Path "lambda_upload.py" -DestinationPath "lambda_upload.zip" -Force

# Packager process-function
Compress-Archive -Path "lambda_s3_to_dynamodb.py" -DestinationPath "lambda_s3_to_dynamodb.zip" -Force
```

### 2. Déployer upload-function

```powershell
aws --endpoint-url=http://localhost:4566 lambda create-function `
  --function-name upload-function `
  --runtime python3.11 `
  --role arn:aws:iam::000000000000:role/lambda-role `
  --handler lambda_upload.lambda_handler `
  --zip-file fileb://lambda_upload.zip `
  --environment Variables="{BUCKET_NAME=mon-bucket-tp}"
```

### 3. Déployer process-function

```powershell
aws --endpoint-url=http://localhost:4566 lambda create-function `
  --function-name process-function `
  --runtime python3.11 `
  --role arn:aws:iam::000000000000:role/lambda-role `
  --handler lambda_s3_to_dynamodb.lambda_handler `
  --zip-file fileb://lambda_s3_to_dynamodb.zip `
  --environment Variables="{TABLE_NAME=tp-results}"
```

### 4. Configurer le trigger S3

```powershell
aws --endpoint-url=http://localhost:4566 s3api put-bucket-notification-configuration `
  --bucket mon-bucket-tp `
  --notification-configuration '{
    "LambdaFunctionConfigurations": [{
      "LambdaFunctionArn": "arn:aws:lambda:us-east-1:000000000000:function:process-function",
      "Events": ["s3:ObjectCreated:*"]
    }]
  }'
```

## ✅ Tests et validation

### Test complet du workflow

#### 1. Invoquer la première Lambda

```powershell
# Créer un fichier payload
@"
{"name": "validation-test.txt", "content": "Test complet du workflow Lambda - S3 - DynamoDB"}
"@ | Out-File -FilePath "payload.json" -Encoding UTF8

# Invoquer la fonction
aws --endpoint-url=http://localhost:4566 lambda invoke `
  --function-name upload-function `
  --cli-binary-format raw-in-base64-out `
  --payload file://payload.json `
  response.json

# Voir la réponse
Get-Content response.json
```

#### 2. Vérifier l'objet dans S3

```powershell
# Lister les objets
aws --endpoint-url=http://localhost:4566 s3 ls s3://mon-bucket-tp/

# Télécharger et afficher le contenu
aws --endpoint-url=http://localhost:4566 s3 cp s3://mon-bucket-tp/validation-test.txt -
```

#### 3. Vérifier le déclenchement de la seconde Lambda

```powershell
# Créer un événement S3 simulé pour test manuel
@"
{
  "Records": [{
    "eventVersion": "2.1",
    "eventSource": "aws:s3",
    "eventTime": "2026-03-10T10:18:23.000Z",
    "eventName": "ObjectCreated:Put",
    "s3": {
      "bucket": {"name": "mon-bucket-tp"},
      "object": {"key": "validation-test.txt", "size": 47}
    }
  }]
}
"@ | Out-File -FilePath "s3-event.json" -Encoding UTF8

# Invoquer manuellement (pour test)
aws --endpoint-url=http://localhost:4566 lambda invoke `
  --function-name process-function `
  --cli-binary-format raw-in-base64-out `
  --payload file://s3-event.json `
  output.json
```

#### 4. Vérifier l'enregistrement DynamoDB

```powershell
# Scanner tous les enregistrements
aws --endpoint-url=http://localhost:4566 dynamodb scan --table-name tp-results

# Récupérer un enregistrement spécifique
aws --endpoint-url=http://localhost:4566 dynamodb get-item `
  --table-name tp-results `
  --key '{"id": {"S": "mon-bucket-tp/validation-test.txt"}}'
```

### Résultats attendus

✅ **upload-function** : StatusCode 200, fichier créé dans S3  
✅ **S3** : Fichier présent avec le bon contenu  
✅ **process-function** : StatusCode 200, 1 enregistrement traité  
✅ **DynamoDB** : Enregistrement créé avec toutes les métadonnées  

## 📝 Commandes utiles

### Gestion de LocalStack

```powershell
# Voir les logs
docker logs localstack

# Voir les logs en temps réel
docker logs -f localstack

# Arrêter LocalStack
docker stop localstack

# Redémarrer LocalStack
docker start localstack

# Supprimer le conteneur
docker rm -f localstack
```

### Gestion des Lambdas

```powershell
# Lister les fonctions
aws --endpoint-url=http://localhost:4566 lambda list-functions

# Mettre à jour une fonction
aws --endpoint-url=http://localhost:4566 lambda update-function-code `
  --function-name upload-function `
  --zip-file fileb://lambda_upload.zip

# Supprimer une fonction
aws --endpoint-url=http://localhost:4566 lambda delete-function `
  --function-name upload-function
```

### Gestion S3

```powershell
# Lister les buckets
aws --endpoint-url=http://localhost:4566 s3 ls

# Lister le contenu d'un bucket
aws --endpoint-url=http://localhost:4566 s3 ls s3://mon-bucket-tp/

# Supprimer un fichier
aws --endpoint-url=http://localhost:4566 s3 rm s3://mon-bucket-tp/test.txt

# Vider un bucket
aws --endpoint-url=http://localhost:4566 s3 rm s3://mon-bucket-tp/ --recursive
```

### Gestion DynamoDB

```powershell
# Lister les tables
aws --endpoint-url=http://localhost:4566 dynamodb list-tables

# Scanner une table
aws --endpoint-url=http://localhost:4566 dynamodb scan --table-name tp-results

# Compter les enregistrements
aws --endpoint-url=http://localhost:4566 dynamodb scan `
  --table-name tp-results `
  --select COUNT

# Supprimer un enregistrement
aws --endpoint-url=http://localhost:4566 dynamodb delete-item `
  --table-name tp-results `
  --key '{"id": {"S": "mon-bucket-tp/test.txt"}}'
```

## 📁 Structure du projet

```
AWS/
├── lambda_upload.py                 # Lambda 1: Upload vers S3
├── lambda_s3_to_dynamodb.py        # Lambda 2: S3 → DynamoDB
├── lambda_upload.zip               # Package Lambda 1
├── lambda_s3_to_dynamodb.zip       # Package Lambda 2
├── payload.json                    # Payload de test pour Lambda 1
├── payload-validation.json         # Payload de validation
├── s3-event-validation.json        # Événement S3 simulé
├── trust-policy.json               # Politique de confiance IAM
├── VALIDATION.md                   # Guide de validation détaillé
└── README.md                       # Ce fichier
```

## 🎓 Concepts démontrés

### Serverless
- ✅ Fonctions **stateless** : aucun état persistant entre les invocations
- ✅ Architecture **event-driven** : déclenchement par événements S3
- ✅ **Auto-scaling** : géré automatiquement par AWS Lambda

### AWS Services
- ✅ **Lambda** : Compute serverless
- ✅ **S3** : Stockage d'objets
- ✅ **DynamoDB** : Base de données NoSQL
- ✅ **S3 Event Notifications** : Intégration entre services

### Bonnes pratiques
- ✅ Utilisation du **SDK AWS** (boto3)
- ✅ **Variables d'environnement** pour la configuration
- ✅ **Gestion d'erreurs** avec try/catch
- ✅ **Logging** pour le debugging
- ✅ **Validation des données** en entrée

## 🔍 Debugging

### Voir les logs d'une Lambda

```powershell
# Logs LocalStack
docker logs localstack --tail 100

# Filtrer par fonction
docker logs localstack 2>&1 | Select-String -Pattern "upload-function"
```

### Problèmes courants

**Lambda ne se déclenche pas automatiquement**
- Vérifier la configuration du trigger S3
- Tester manuellement avec un événement simulé
- Vérifier les logs LocalStack

**Erreur d'encodage UTF-8**
- Utiliser `Set-Content -Encoding UTF8` pour créer les fichiers
- Éviter les BOM (Byte Order Mark)

**Credentials non trouvées**
- Configurer AWS CLI avec des credentials fictives
- Utiliser `aws configure` ou variables d'environnement

## 🚀 Pour aller plus loin

### Améliorations possibles
- [ ] Ajouter la validation des types de fichiers
- [ ] Implémenter la gestion des fichiers volumineux
- [ ] Ajouter un système de notification (SNS)
- [ ] Créer une API Gateway pour exposer les fonctions
- [ ] Ajouter des tests unitaires
- [ ] Implémenter des métriques et monitoring
- [ ] Gérer la suppression d'objets S3

### Extensions
- **SQS** : File d'attente pour le traitement asynchrone
- **SNS** : Notifications par email/SMS
- **API Gateway** : Exposition HTTP des Lambdas
- **Step Functions** : Orchestration de workflows complexes

## 📚 Ressources

- [AWS Lambda Documentation](https://docs.aws.amazon.com/lambda/)
- [LocalStack Documentation](https://docs.localstack.cloud/)
- [Boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [AWS CLI Reference](https://docs.aws.amazon.com/cli/latest/reference/)

## 👨‍💻 Auteur

TP réalisé dans le cadre du cours Cloud Computing et Serverless - MBA2

---

**Date** : Mars 2026  
**Technologies** : AWS Lambda, S3, DynamoDB, LocalStack, Docker, Python, boto3
