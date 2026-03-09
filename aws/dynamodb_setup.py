#!/usr/bin/env python3
"""
dynamodb_setup.py
Run this ONE TIME from your computer (not the Pi) to create the DynamoDB table.

Requirements:
  pip install boto3

Setup:
  aws configure   <-- run this first to set your AWS credentials
"""

import boto3

# Connect to DynamoDB in your chosen AWS region
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

# Create the table
table = dynamodb.create_table(
    TableName='rfid-spotify-mappings',

    # 'rfid_id' is the unique key — one entry per card
    KeySchema=[
        {'AttributeName': 'rfid_id', 'KeyType': 'HASH'}
    ],
    AttributeDefinitions=[
        {'AttributeName': 'rfid_id', 'AttributeType': 'S'}  # S = String
    ],

    # PAY_PER_REQUEST means you only pay when the table is actually used
    BillingMode='PAY_PER_REQUEST'
)

print("Creating table, please wait...")
table.wait_until_exists()
print("Table created successfully:", table.table_name)
