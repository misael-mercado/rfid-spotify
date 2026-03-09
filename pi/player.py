#!/usr/bin/env python3
"""
player.py
The main record player program. Run this on the Raspberry Pi at startup.

What it does:
  1. Waits for an RFID card to be scanned
  2. Fetches the Spotify URI for that card from your AWS REST API (GET request)
  3. Plays the song/album on Spotify through Raspotify

If a card has no song saved, it prints an error and waits for the next scan.

Usage:
  python3 player.py
"""

import RPi.GPIO as GPIO
from mfrc522 import SimpleMFRC522
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import requests
from time import sleep

# -------------------------------------------------------
# FILL THESE IN with your own values
# -------------------------------------------------------
DEVICE_ID     = "YOUR_DEVICE_ID"      # Raspotify device ID from Spotify
CLIENT_ID     = "YOUR_CLIENT_ID"      # From Spotify Developer Dashboard
CLIENT_SECRET = "YOUR_CLIENT_SECRET"  # From Spotify Developer Dashboard
API_BASE_URL  = "YOUR_API_GATEWAY_URL"  # Your AWS API Gateway base URL
# -------------------------------------------------------

def get_spotify_uri(rfid_id):
    """
    Makes a GET request to your AWS REST API to look up the Spotify URI
    saved for this RFID card.

    Returns the URI string if found, or None if the card isn't registered.
    """
    try:
        res = requests.get(f"{API_BASE_URL}/rfid/{rfid_id}")

        if res.status_code == 200:
            data = res.json()
            return data['spotify_uri']

        elif res.status_code == 404:
            # Card exists but has no song saved
            print(f"Error: No song found for card ID {rfid_id}. Register it first with register.py.")
            return None

        else:
            print(f"Unexpected API error: {res.status_code} - {res.text}")
            return None

    except requests.exceptions.RequestException as e:
        print(f"Network error talking to AWS: {e}")
        return None


def play_uri(sp, spotify_uri):
    """
    Plays a Spotify URI (track, album, or playlist) on the Raspberry Pi.
    Handles both tracks (uris=[]) and albums/playlists (context_uri=).
    """
    # Transfer playback to the Pi in case it's playing somewhere else
    sp.transfer_playback(device_id=DEVICE_ID, force_play=False)
    sleep(1)  # give Spotify a moment to switch devices

    # Tracks use 'uris', albums and playlists use 'context_uri'
    if ':track:' in spotify_uri:
        sp.start_playback(device_id=DEVICE_ID, uris=[spotify_uri])
    else:
        sp.start_playback(device_id=DEVICE_ID, context_uri=spotify_uri)

    print(f"Now playing: {spotify_uri}")


# --- Main program ---

reader = SimpleMFRC522()

# Authenticate with Spotify once at startup
sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    redirect_uri="http://localhost:8080",
    scope="user-read-playback-state,user-modify-playback-state"
))

print("=== RFID Spotify Record Player ===")
print("Ready! Scan a vinyl to play music.\n")

try:
    while True:
        try:
            print("Waiting for a card scan...")

            # Block here until a card is scanned
            rfid_id = reader.read()[0]
            print(f"Card scanned! ID: {rfid_id}")

            # Fetch the Spotify URI from AWS
            spotify_uri = get_spotify_uri(rfid_id)

            # If a URI was found, play it
            if spotify_uri:
                play_uri(sp, spotify_uri)

            sleep(2)  # short pause before listening for next scan

        except Exception as e:
            # Catch things like Spotify timeout or no active device errors
            # and keep the loop going rather than crashing
            print(f"Error: {e} — trying again...")
            sleep(2)

finally:
    GPIO.cleanup()
