import os
import boto3
import json
from datetime import datetime

# Nombre de la tabla pasado como variable de entorno
TABLE_NAME = os.environ['TABLE_NAME']

# Inicializar recurso DynamoDB
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(TABLE_NAME)

def lambda_handler(event, context):
    """
    Lambda para procesar eventos de Fog Node.
    Recibe JSON con métricas y guarda en DynamoDB.
    """

    # --- LOG DE DEPURACIÓN ---
    print("DEBUG: evento recibido:", json.dumps(event))

    # Si API Gateway envía el payload en "body" como string
    if 'body' in event:
        try:
            alert_data = json.loads(event['body'])
        except Exception as e:
            print("ERROR: JSON inválido en body:", str(e))
            return {
                'statusCode': 400,
                'body': json.dumps({'error': f'Invalid JSON: {str(e)}'})
            }
    else:
        alert_data = event

    # --- Validación mínima para DynamoDB ---
    if 'alert_id' not in alert_data:
        alert_data['alert_id'] = str(datetime.utcnow().timestamp())  # Genera un id único temporal
        print("WARNING: alert_id faltante, se asigna temporal:", alert_data['alert_id'])

    alert_data.setdefault('timestamp', datetime.utcnow().isoformat())
    alert_data.setdefault('node_id', 'unknown')
    alert_data.setdefault('severity', 'INFO')

    # --- Guardar en DynamoDB ---
    try:
        print("DEBUG: guardando en DynamoDB:", json.dumps(alert_data))
        table.put_item(Item=alert_data)
    except Exception as e:
        print("ERROR: fallo al guardar en DynamoDB:", str(e))
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

    # Respuesta exitosa
    return {
        'statusCode': 200,
        'body': json.dumps({'message': 'Alert stored successfully'})
    }
