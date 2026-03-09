#!/usr/bin/env python3
"""
register.py
Run this on the Raspberry Pi to assign a Spotify song or album to an RFID card.

Steps:
  1. Scan the RFID card
  2. Paste a Spotify link (e.g. https://open.spotify.com/track/2vSLxBSZoK0eha4AuhZlXV)
  3. Optionally give it a label (e.g. "Thriller - Michael Jackson")
  4. The mapping is saved to DynamoDB via your AWS REST API

Usage:
  python3 register.py
"""

import RPi.GPIO as GPIO
from mfrc522 import SimpleMFRC522
import requests

# -------------------------------------------------------
# FILL THIS IN: your API Gateway base URL from AWS console
# Example: "https://abc123.execute-api.us-east-1.amazonaws.com"
# -------------------------------------------------------
API_BASE_URL = "YOUR_API_GATEWAY_URL"

reader = SimpleMFRC522()


def spotify_link_to_uri(link):
    """
    Converts a Spotify share link into a URI that the API can use.

    Example input:  https://open.spotify.com/track/2vSLxBSZoK0eha4AuhZlXV
    Example output: spotify:track:2vSLxBSZoK0eha4AuhZlXV

    Also accepts album and playlist links.
    """
    # If it's already a URI (e.g. spotify:track:...), return as-is
    if link.startswith('spotify:'):
        return link

    # Strip query parameters like ?si=...
    link = link.split('?')[0]

    # Extract the type and ID from the URL
    # URL format: https://open.spotify.com/{type}/{id}
    parts = link.strip('/').split('/')
    if 'open.spotify.com' in parts:
        idx = parts.index('open.spotify.com')
        spotify_type = parts[idx + 1]   # e.g. "track", "album", "playlist"
        spotify_id = parts[idx + 2]     # the unique ID
        return f"spotify:{spotify_type}:{spotify_id}"

    print("Couldn't convert that link. Try pasting it directly as a URI.")
    return None


try:
    print("=== RFID Card Registration ===")
    print("Scan the card you want to assign a song to...")

    # Step 1: Read the card
    rfid_id = reader.read()[0]
    print(f"Card scanned! ID: {rfid_id}")

    # Step 2: Ask the user for a Spotify link
    spotify_input = input("Paste a Spotify link or URI for this card: ").strip()
    spotify_uri = spotify_link_to_uri(spotify_input)

    if not spotify_uri:
        print("Invalid Spotify link. Please try again.")
        exit()

    # Step 3: Optional label
    label = input("Give this card a name (optional, press Enter to skip): ").strip()

    # Step 4: Send to AWS via REST API (POST request)
    print("Saving to AWS...")
    res = requests.post(
        f"{API_BASE_URL}/rfid",
        json={
            'rfid_id': str(rfid_id),
            'spotify_uri': spotify_uri,
            'label': label
        }
    )

    if res.status_code == 200:
        print(f"Success! Card {rfid_id} is now linked to {spotify_uri}")
    else:
        print(f"Error saving to AWS: {res.status_code} - {res.text}")

finally:
    GPIO.cleanup()
