# Azure Functions - Projet Cloud Computing

## 📋 Description

Ce projet contient deux Azure Functions serverless qui travaillent ensemble pour uploader et traiter des fichiers.

## 🔧 Fonctions

### 1. **httpTrigger2** (HTTP Trigger)
- **Type**: Trigger HTTP POST
- **Endpoint**: `/api/httpTrigger2`
- **Fonction**: Upload de fichiers vers Azure Blob Storage
- **Entrée**: JSON avec `nom` (nom du fichier) et `contenu` (contenu du fichier)
- **Sortie**: Fichier stocké dans le container `uploads`

**Exemple d'utilisation**:
```json
POST /api/httpTrigger2
{
  "nom": "monFichier.txt",
  "contenu": "Contenu du fichier..."
}
```

### 2. **storageBlobTrigger1** (Blob Trigger)
- **Type**: Trigger automatique sur Blob Storage
- **Fonction**: Traitement automatique des fichiers uploadés
- **Déclenchement**: Dès qu'un nouveau fichier apparaît dans `uploads/{name}`
- **Actions**:
  - Récupère les métadonnées du fichier (nom, taille, contenu)
  - Crée un extrait du contenu (max 200 caractères)
  - Enregistre les informations dans Azure Table Storage (`blobprocessing`)

## 🔄 Flux de travail

1. Un utilisateur envoie une requête POST à `httpTrigger2` avec un fichier
2. Le fichier est stocké dans Blob Storage (container `uploads`)
3. `storageBlobTrigger1` se déclenche automatiquement
4. Les métadonnées du fichier sont enregistrées dans Table Storage

## 🛠️ Technologies

- Azure Functions (Node.js)
- Azure Blob Storage
- Azure Table Storage
- Azurite (émulateur local)

## 🚀 Démarrage local

```bash
npm install
func start
```



# Logs à la fin de la partie 3 :

```bash
[2026-03-10T09:32:48.490Z] Debugger listening on ws://127.0.0.1:9229/4c574ba9-4883-4ce3-8955-5a4038ecfe57       
[2026-03-10T09:32:48.491Z] For help, see: https://nodejs.org/en/docs/inspector
[2026-03-10T09:32:48.501Z] Worker process started and initialized.
[2026-03-10T09:32:49.031Z] Debugger attached.
[2026-03-10T09:32:53.499Z] Host lock lease acquired by instance ID '00000000000000000000000065F94FEC'.
[2026-03-10T09:34:32.942Z] Debugger ending on ws://127.0.0.1:9229/4c574ba9-4883-4ce3-8955-5a4038ecfe57
[2026-03-10T09:34:32.943Z] For help, see: https://nodejs.org/en/docs/inspector
[2026-03-10T09:34:33.017Z] Debugger attached.
[2026-03-10T09:34:43.141Z] Executing 'Functions.httpTrigger2' (Reason='This function was programmatically called via the host APIs.', Id=5efc6aec-4a4e-414d-9c17-cca74640297c)
[2026-03-10T09:34:43.190Z] Azure Function HTTP trigger - Upload to Blob Storage
[2026-03-10T09:34:43.220Z] Fichier "fichier-test.txt" uploadé avec succès dans le container "uploads"
[2026-03-10T09:34:43.221Z] Executed 'Functions.httpTrigger2' (Succeeded, Id=5efc6aec-4a4e-414d-9c17-cca74640297c, Duration=80ms)
[2026-03-10T09:34:45.308Z] Executing 'Functions.storageBlobTrigger1' (Reason='New blob detected(LogsAndContainerScan): uploads/fichier-test.txt', Id=7515de28-19c3-4ea8-948c-545d17b119d5)
[2026-03-10T09:34:45.308Z] Trigger Details: MessageId: 5ccaa134-fac2-4e6f-92a9-5f1db0d8be44, DequeueCount: 1, InsertedOn: 2026-03-10T09:34:45.000+00:00, BlobCreated: 2026-03-10T09:34:43.000+00:00, BlobLastModified: 2026-03-10T09:34:43.000+00:00
[2026-03-10T09:34:45.322Z] Blob Trigger activé pour le fichier: "fichier-test.txt"
[2026-03-10T09:34:45.332Z] Enregistrement créé dans Table Storage pour le fichier: fichier-test.txt
[2026-03-10T09:34:45.333Z]   - Taille: 15 bytes
[2026-03-10T09:34:45.334Z]   - Date de traitement: 2026-03-10T09:34:45.327Z
[2026-03-10T09:34:45.334Z]   - Extrait: Contenu de test...
[2026-03-10T09:34:45.335Z] Executed 'Functions.storageBlobTrigger1' (Succeeded, Id=7515de28-19c3-4ea8-948c-545d17b119d5, Duration=48ms)
[2026-03-10T09:36:26.241Z] Waiting for the debugger to disconnect...
[2026-03-10T09:36:26.241Z] Debugger listening on ws://127.0.0.1:9229/ed195d20-ba96-4803-8c21-bc1f51c9533b       
[2026-03-10T09:36:26.242Z] For help, see: https://nodejs.org/en/docs/inspector
[2026-03-10T09:36:26.250Z] Worker process started and initialized.
[2026-03-10T09:36:26.786Z] Debugger attached.
[2026-03-10T09:36:31.253Z] Host lock lease acquired by instance ID '00000000000000000000000065F94FEC'.

```

# Exécuté via une requete :

```bash
Invoke-RestMethod -Uri "http://localhost:7071/api/httpTrigger2" -Method POST -ContentType "application/json" -Body '{"nom":"fichier-test.txt","contenu":"Contenu de test"}'
```