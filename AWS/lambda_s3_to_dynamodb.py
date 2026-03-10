import json
import boto3
import os
from datetime import datetime
from decimal import Decimal

# Initialiser les clients AWS
s3_client = boto3.client(
    's3',
    endpoint_url='http://host.docker.internal:4566',
    aws_access_key_id='test',
    aws_secret_access_key='test',
    region_name='us-east-1'
)

dynamodb = boto3.resource(
    'dynamodb',
    endpoint_url='http://host.docker.internal:4566',
    aws_access_key_id='test',
    aws_secret_access_key='test',
    region_name='us-east-1'
)

def lambda_handler(event, context):
    """
    Fonction Lambda déclenchée par un événement S3 ObjectCreated
    Lit le fichier S3 et enregistre les métadonnées dans DynamoDB
    
    Args:
        event: événement S3 contenant les informations sur l'objet créé
        context: contexte d'exécution Lambda
    
    Returns:
        dict: réponse avec statusCode et message
    """
    try:
        # Nom de la table DynamoDB
        table_name = os.environ.get('TABLE_NAME', 'tp-results')
        table = dynamodb.Table(table_name)
        
        # Parser l'événement S3
        print(f"Event received: {json.dumps(event)}")
        
        # Un événement S3 peut contenir plusieurs records
        for record in event.get('Records', []):
            # Extraire les informations du bucket et de l'objet
            s3_info = record.get('s3', {})
            bucket_name = s3_info.get('bucket', {}).get('name')
            object_key = s3_info.get('object', {}).get('key')
            object_size = s3_info.get('object', {}).get('size', 0)
            
            print(f"Processing file: {object_key} from bucket: {bucket_name}")
            
            # Lire le contenu du fichier depuis S3
            response = s3_client.get_object(
                Bucket=bucket_name,
                Key=object_key
            )
            
            # Lire le contenu (limité à 1000 caractères pour l'exemple)
            file_content = response['Body'].read().decode('utf-8')
            content_preview = file_content[:1000] if len(file_content) > 1000 else file_content
            
            # Préparer l'enregistrement pour DynamoDB
            timestamp = datetime.utcnow().isoformat()
            item = {
                'id': f"{bucket_name}/{object_key}",  # Clé primaire unique
                'fileName': object_key,
                'bucket': bucket_name,
                'fileSize': Decimal(str(object_size)),  # DynamoDB utilise Decimal pour les nombres
                'contentPreview': content_preview,
                'timestamp': timestamp,
                'eventTime': record.get('eventTime', ''),
                'contentLength': len(file_content)
            }
            
            # Écrire dans DynamoDB
            table.put_item(Item=item)
            
            print(f"Successfully stored metadata for {object_key} in DynamoDB")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Successfully processed S3 events',
                'recordsProcessed': len(event.get('Records', []))
            })
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e)
            })
        }
