# Validation du Workflow Serverless

## Architecture
```
JSON Payload → Lambda (upload-function) → S3 → Lambda (process-function) → DynamoDB
```

## Étape 1 - Invoquer la première Lambda

### Commande
```powershell
aws --endpoint-url=http://localhost:4566 lambda invoke `
  --function-name upload-function `
  --cli-binary-format raw-in-base64-out `
  --payload file://payload-validation.json `
  response.json
```

### Résultat attendu
```json
{
  "statusCode": 200,
  "body": "{\"message\": \"File validation-test.txt uploaded successfully to mon-bucket-tp\", \"bucket\": \"mon-bucket-tp\", \"key\": \"validation-test.txt\"}"
}
```

## Étape 2 - Vérifier l'objet dans S3

### Commande
```powershell
aws --endpoint-url=http://localhost:4566 s3 ls s3://mon-bucket-tp/
```

### Résultat attendu
```
2026-03-10 11:18:23         47 validation-test.txt
```

### Vérifier le contenu
```powershell
aws --endpoint-url=http://localhost:4566 s3 cp s3://mon-bucket-tp/validation-test.txt -
```

### Résultat attendu
```
Test complet du workflow Lambda - S3 - DynamoDB
```

## Étape 3 - Déclencher la seconde Lambda (simulation manuelle)

### Commande
```powershell
aws --endpoint-url=http://localhost:4566 lambda invoke `
  --function-name process-function `
  --cli-binary-format raw-in-base64-out `
  --payload file://s3-event-validation.json `
  output-validation.json
```

### Résultat attendu
```json
{
  "statusCode": 200,
  "body": "{\"message\": \"Successfully processed S3 events\", \"recordsProcessed\": 1}"
}
```

## Étape 4 - Vérifier l'enregistrement DynamoDB

### Commande pour compter les enregistrements
```powershell
aws --endpoint-url=http://localhost:4566 dynamodb scan --table-name tp-results --select COUNT
```

### Commande pour voir un enregistrement spécifique
```powershell
aws --endpoint-url=http://localhost:4566 dynamodb get-item `
  --table-name tp-results `
  --key '{\"id\": {\"S\": \"mon-bucket-tp/validation-test.txt\"}}'
```

### Résultat attendu (structure)
```json
{
  "Item": {
    "id": { "S": "mon-bucket-tp/validation-test.txt" },
    "fileName": { "S": "validation-test.txt" },
    "bucket": { "S": "mon-bucket-tp" },
    "fileSize": { "N": "47" },
    "contentPreview": { "S": "Test complet du workflow Lambda - S3 - DynamoDB" },
    "contentLength": { "N": "47" },
    "timestamp": { "S": "2026-03-10T10:19:41.928021" },
    "eventTime": { "S": "2026-03-10T10:18:23.000Z" }
  }
}
```

## Étape 5 - Vérifier les logs LocalStack (optionnel)

### Commande
```powershell
docker logs localstack --tail 100
```

## Configuration du trigger S3 (automatique)

### Vérifier la configuration du trigger
```powershell
aws --endpoint-url=http://localhost:4566 s3api get-bucket-notification-configuration --bucket mon-bucket-tp
```

### Résultat attendu
```json
{
  "LambdaFunctionConfigurations": [
    {
      "Id": "6f6f2161",
      "LambdaFunctionArn": "arn:aws:lambda:us-east-1:000000000000:function:process-function",
      "Events": ["s3:ObjectCreated:*"]
    }
  ]
}
```

## Résumé des validations

✅ **Lambda 1 (upload-function)** : Reçoit JSON, écrit dans S3  
✅ **S3** : Fichier créé avec le bon contenu  
✅ **S3 Trigger** : Configuré pour déclencher Lambda 2  
✅ **Lambda 2 (process-function)** : Lit S3, écrit dans DynamoDB  
✅ **DynamoDB** : Enregistrement créé avec toutes les métadonnées  

## Workflow complet validé 🎯
