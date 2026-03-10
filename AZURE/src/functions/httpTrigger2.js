const { app } = require('@azure/functions');
const { BlobServiceClient } = require('@azure/storage-blob');

app.http('httpTrigger2', {
    methods: ['POST'],
    authLevel: 'anonymous',
    handler: async (request, context) => {
        context.log('Azure Function HTTP trigger - Upload to Blob Storage');

        try {
            // Récupérer les données JSON de la requête
            const body = await request.json();
            
            // Validation des données requises
            if (!body.nom || !body.contenu) {
                return {
                    status: 400,
                    body: JSON.stringify({
                        error: 'Les champs "nom" et "contenu" sont requis'
                    }),
                    headers: {
                        'Content-Type': 'application/json'
                    }
                };
            }

            // Connexion au Blob Storage (Azurite en local)
            const connectionString = process.env.AzureWebJobsStorage;
            const blobServiceClient = BlobServiceClient.fromConnectionString(connectionString);
            
            // Définir le nom du container
            const containerName = 'uploads';
            const containerClient = blobServiceClient.getContainerClient(containerName);
            
            // Créer le container s'il n'existe pas
            await containerClient.createIfNotExists();
            
            // Créer un blob avec le nom fourni
            const blobName = body.nom;
            const blockBlobClient = containerClient.getBlockBlobClient(blobName);
            
            // Upload du contenu
            const content = body.contenu;
            await blockBlobClient.upload(content, Buffer.byteLength(content));
            
            context.log(`Fichier "${blobName}" uploadé avec succès dans le container "${containerName}"`);
            
            // Réponse de succès
            return {
                status: 200,
                body: JSON.stringify({
                    message: 'Fichier uploadé avec succès',
                    nom: blobName,
                    container: containerName,
                    taille: Buffer.byteLength(content)
                }),
                headers: {
                    'Content-Type': 'application/json'
                }
            };
            
        } catch (error) {
            context.error('Erreur lors de l\'upload:', error);
            
            return {
                status: 500,
                body: JSON.stringify({
                    error: 'Erreur lors de l\'upload du fichier',
                    details: error.message
                }),
                headers: {
                    'Content-Type': 'application/json'
                }
            };
        }
    }
});
