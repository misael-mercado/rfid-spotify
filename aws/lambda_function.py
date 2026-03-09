#!/usr/bin/env python3
"""
lambda_function.py
Deploy this to AWS Lambda. It handles two actions:

  GET  /rfid/{rfid_id}         -> returns the Spotify URI saved for that card
  POST /rfid                   -> saves a new RFID-to-Spotify mapping

How to deploy:
  1. Go to AWS Console -> Lambda -> Create Function
  2. Runtime: Python 3.11
  3. Paste this code in
  4. Add a trigger: API Gateway (HTTP API)
  5. Set environment variable: TABLE_NAME = rfid-spotify-mappings
  6. Give the Lambda role permission to access DynamoDB
"""

import json
import os
import boto3
from boto3.dynamodb.conditions import Key

# DynamoDB table name comes from an environment variable (set in Lambda console)
TABLE_NAME = os.environ.get('TABLE_NAME', 'rfid-spotify-mappings')

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    """
    Main entry point for Lambda.
    Routes requests based on HTTP method.
    """
    method = event.get('requestContext', {}).get('http', {}).get('method', '')
    path_params = event.get('pathParameters') or {}
    rfid_id = path_params.get('rfid_id')

    # --- GET: fetch Spotify URI for a given RFID card ---
    if method == 'GET' and rfid_id:
        return get_mapping(rfid_id)

    # --- POST: save a new RFID-to-Spotify mapping ---
    elif method == 'POST':
        body = json.loads(event.get('body', '{}'))
        return save_mapping(body)

    # --- Anything else is not supported ---
    else:
        return response(400, {'error': 'Invalid request'})


def get_mapping(rfid_id):
    """
    Look up the Spotify URI saved for this RFID card.
    Returns 404 if the card hasn't been registered yet.
    """
    result = table.get_item(Key={'rfid_id': str(rfid_id)})
    item = result.get('Item')

    if not item:
        return response(404, {'error': f'No song found for card ID: {rfid_id}'})

    return response(200, {
        'rfid_id': item['rfid_id'],
        'spotify_uri': item['spotify_uri'],
        'label': item.get('label', '')  # optional friendly name
    })


def save_mapping(body):
    """
    Save an RFID card ID and its Spotify URI to DynamoDB.
    Expected body: { "rfid_id": "123456", "spotify_uri": "spotify:track:...", "label": "My Song" }
    """
    rfid_id = body.get('rfid_id')
    spotify_uri = body.get('spotify_uri')
    label = body.get('label', '')

    # Make sure required fields are present
    if not rfid_id or not spotify_uri:
        return response(400, {'error': 'rfid_id and spotify_uri are required'})

    # Save to DynamoDB
    table.put_item(Item={
        'rfid_id': str(rfid_id),
        'spotify_uri': spotify_uri,
        'label': label
    })

    return response(200, {'message': f'Saved: card {rfid_id} -> {spotify_uri}'})


def response(status_code, body):
    """Helper to format HTTP responses correctly for API Gateway."""
    return {
        'statusCode': status_code,
        'headers': {'Content-Type': 'application/json'},
        'body': json.dumps(body)
    }
