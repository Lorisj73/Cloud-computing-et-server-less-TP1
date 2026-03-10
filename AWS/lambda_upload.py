import json
import boto3
import os

# Initialiser le client S3
s3_client = boto3.client(
    's3',
    endpoint_url='http://host.docker.internal:4566',  # Pour LocalStack depuis un conteneur
    aws_access_key_id='test',
    aws_secret_access_key='test',
    region_name='us-east-1'
)

def lambda_handler(event, context):
    """
    Fonction Lambda pour uploader un fichier vers S3
    
    Args:
        event: dict contenant 'name' (nom du fichier) et 'content' (contenu du fichier)
        context: contexte d'exécution Lambda
    
    Returns:
        dict: réponse avec statusCode et message
    """
    try:
        # Récupérer les données de l'événement
        file_name = event.get('name')
        file_content = event.get('content')
        
        # Validation
        if not file_name or not file_content:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'error': 'Missing required fields: name and content'
                })
            }
        
        # Nom du bucket (configuré comme variable d'environnement ou hardcodé)
        bucket_name = os.environ.get('BUCKET_NAME', 'mon-bucket-tp')
        
        # Upload vers S3
        s3_client.put_object(
            Bucket=bucket_name,
            Key=file_name,
            Body=file_content.encode('utf-8')
        )
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': f'File {file_name} uploaded successfully to {bucket_name}',
                'bucket': bucket_name,
                'key': file_name
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e)
            })
        }
