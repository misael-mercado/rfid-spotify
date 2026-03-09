#!/usr/bin/env python3
"""
read.py
Run this on the Raspberry Pi to find out the ID of an RFID card.
You'll need this ID when registering a card with register.py.

Usage:
  python3 read.py
"""

import RPi.GPIO as GPIO
from mfrc522 import SimpleMFRC522

reader = SimpleMFRC522()

try:
    print("Waiting for you to scan an RFID sticker/card...")
    id = reader.read()[0]  # read()[0] gives just the ID number, not the text
    print(f"The ID for this card is: {id}")

finally:
    GPIO.cleanup()  # always clean up GPIO pins when done
