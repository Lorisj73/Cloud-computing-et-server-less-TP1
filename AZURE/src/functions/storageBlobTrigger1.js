const { app } = require('@azure/functions');
const { TableClient } = require('@azure/data-tables');

app.storageBlob('storageBlobTrigger1', {
    path: 'uploads/{name}',
    connection: 'AzureWebJobsStorage',
    handler: async (blob, context) => {
        context.log(`Blob Trigger activé pour le fichier: "${context.triggerMetadata.name}"`);
        
        try {
            // Récupérer les métadonnées du blob
            const blobName = context.triggerMetadata.name;
            const blobSize = blob.length;
            const blobContent = blob.toString('utf-8');
            
            // Créer un extrait du contenu (max 200 caractères)
            const contentExtract = blobContent.length > 200 
                ? blobContent.substring(0, 200) + '...' 
                : blobContent;
            
            // Connexion au Table Storage
            const connectionString = process.env.AzureWebJobsStorage;
            const tableName = 'blobprocessing';
            const tableClient = TableClient.fromConnectionString(connectionString, tableName, {
                allowInsecureConnection: true  // Nécessaire pour Azurite en local
            });
            
            // Créer la table si elle n'existe pas
            await tableClient.createTable();
            
            // Préparer l'entité pour Table Storage
            // PartitionKey: date au format YYYY-MM-DD
            // RowKey: timestamp + nom du fichier pour garantir l'unicité
            const now = new Date();
            const partitionKey = now.toISOString().split('T')[0]; // YYYY-MM-DD
            const rowKey = `${now.getTime()}_${blobName.replace(/[^a-zA-Z0-9]/g, '_')}`;
            
            const entity = {
                partitionKey: partitionKey,
                rowKey: rowKey,
                fileName: blobName,
                fileSize: blobSize,
                processingDate: now.toISOString(),
                contentExtract: contentExtract,
                contentLength: blobContent.length,
                container: 'uploads'
            };
            
            // Insérer l'entité dans Table Storage
            await tableClient.createEntity(entity);
            
            context.log(`Enregistrement créé dans Table Storage pour le fichier: ${blobName}`);
            context.log(`  - Taille: ${blobSize} bytes`);
            context.log(`  - Date de traitement: ${entity.processingDate}`);
            context.log(`  - Extrait: ${contentExtract.substring(0, 50)}...`);
            
        } catch (error) {
            context.error('Erreur lors du traitement du blob:', error);
            throw error;
        }
    }
});
