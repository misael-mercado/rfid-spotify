# RFID Spotify Record Player 🎵
Built with Raspberry Pi 3 Model B, Python, Spotify API, AWS DynamoDB, and AWS Lambda.

Tap a mini vinyl (RFID tag) on the reader → music plays on Spotify.
Songs are saved to the cloud (AWS) so any card can be registered and updated at any time.

---

---

# Part 1 — Setup

---

## Step 1 — AWS Setup
> Do this from your personal computer, not the Raspberry Pi.

---

### 1a. Install AWS tools

In bash terminal enter:
```
pip install boto3 awscli
```
Then configure your AWS credentials:
```
aws configure
```
It will ask you four things — enter them one at a time:
```
AWS Access Key ID: YOUR_ACCESS_KEY
AWS Secret Access Key: YOUR_SECRET_KEY
Default region name: us-east-1
Default output format: json
```

---

### 1b. Create the DynamoDB table

In bash terminal enter:
```
python3 aws/dynamodb_setup.py
```
You should see:
```
Table created successfully: rfid-spotify-mappings
```

---

### 1c. Create a Lambda function

1. Go to https://console.aws.amazon.com/lambda
2. Click **Create Function**
3. Select **Author from scratch**
4. Set Runtime to **Python 3.11**
5. Click **Create Function**
6. In the code editor, delete everything and paste the contents of `aws/lambda_function.py`
7. Click **Deploy**
8. Go to **Configuration → Environment Variables** and add:
```
TABLE_NAME = rfid-spotify-mappings
```
9. Go to **Configuration → Permissions**, click the role name, and attach the policy:
```
AmazonDynamoDBFullAccess
```

---

### 1d. Create an API Gateway

1. Go to https://console.aws.amazon.com/apigateway
2. Click **Create API** → choose **HTTP API**
3. Click **Add Integration** → choose **Lambda** → select your function
4. Add these two routes:
```
GET  /rfid/{rfid_id}
POST /rfid
```
5. Click **Deploy**
6. Copy your base URL — it looks like:
```
https://abc123xyz.execute-api.us-east-1.amazonaws.com
```
You will need this URL in Step 3.

---

## Step 2 — Raspberry Pi Setup

---

### 2a. Update the Pi

In bash terminal on the Pi enter:
```
sudo apt-get update
```
Then:
```
sudo apt-get upgrade
```

---

### 2b. Enable SPI

In bash terminal enter:
```
sudo raspi-config
```
Go to **Interfacing Options → SPI → Yes**. Then reboot:
```
sudo reboot
```

---

### 2c. Install Python libraries

In bash terminal enter:
```
sudo apt-get install python3-dev python3-pip
```
Then:
```
sudo pip3 install spidev
```
Then:
```
sudo pip3 install mfrc522
```
Then:
```
pip install spotipy requests
```

---

### 2d. Install Raspotify

Raspotify makes your Pi show up as a speaker inside Spotify.

In bash terminal enter:
```
sudo apt-get install curl
```
Then:
```
curl -sL https://dtcooper.github.io/raspotify/install.sh | sh
```
Once installed, open Spotify on your phone or computer and look for **Raspotify** under available devices. Connect to it to confirm it works.

---

## Step 3 — Fill In Your Credentials

Open `pi/player.py` and `pi/register.py` and replace these four lines with your own values:
```
DEVICE_ID     = "YOUR_DEVICE_ID"       ← your Raspotify device ID
CLIENT_ID     = "YOUR_CLIENT_ID"       ← from Spotify Developer Dashboard
CLIENT_SECRET = "YOUR_CLIENT_SECRET"   ← from Spotify Developer Dashboard
API_BASE_URL  = "YOUR_API_GATEWAY_URL" ← from Step 1d
```
To get your **Device ID**, open Spotify and connect to Raspotify. Then go to:
```
https://developer.spotify.com/console/get-users-available-devices/
```
Click **Try It** and find the Raspotify entry in the JSON response. Copy its `id` value.

To get your **Client ID and Client Secret**, go to:
```
https://developer.spotify.com/dashboard
```
Create an app and set the Redirect URI to:
```
http://localhost:8080
```

---

---

# Part 2 — How It Works

---

## Playing a card

When you tap a vinyl on the reader, this is what happens:

```
1. RFID reader detects the card and reads its ID number
         ↓
2. Pi sends a GET request to your AWS REST API:
   GET https://your-api.amazonaws.com/rfid/{card_id}
         ↓
3. API Gateway receives the request and triggers your Lambda function
         ↓
4. Lambda looks up that card ID in DynamoDB and returns the Spotify URI
         ↓
5. Pi receives the Spotify URI and calls the Spotify API to start playback
         ↓
6. Music plays through Raspotify on the Pi
```

---

## Registering a new card

When you run `register.py` and scan a card, this is what happens:

```
1. RFID reader scans the card and reads its ID
         ↓
2. You paste a Spotify link into the terminal
         ↓
3. Pi converts the link to a Spotify URI automatically:
   https://open.spotify.com/track/2vSLxB...  →  spotify:track:2vSLxB...
         ↓
4. Pi sends a POST request to your AWS REST API:
   POST https://your-api.amazonaws.com/rfid
         ↓
5. Lambda saves the mapping to DynamoDB
         ↓
6. That card is now registered — scanning it will play that song
```

---

## Project file structure

```
rfid-spotify/
├── pi/
│   ├── read.py        → scan a card and print its ID number
│   ├── register.py    → assign a Spotify song/album to a card
│   └── player.py      → the main record player loop
├── aws/
│   ├── lambda_function.py   → deploy this to AWS Lambda
│   └── dynamodb_setup.py    → run once to create the DynamoDB table
└── README.md
```

---

---

# Part 3 — Example Demo

---

## Example: Finding a card's ID

In bash terminal enter:
```
python3 pi/read.py
```
The terminal will show:
```
Waiting for you to scan an RFID sticker/card...
```
Tap your card. The terminal will show:
```
The ID for this card is: 712894023651
```

---

## Example: Registering a card

In bash terminal enter:
```
python3 pi/register.py
```
The terminal will show:
```
=== RFID Card Registration ===
Scan the card you want to assign a song to...
```
Tap your RFID card. The terminal will show:
```
Card scanned! ID: 712894023651
Paste a Spotify link or URI for this card:
```
Paste a Spotify link. For example:
```
https://open.spotify.com/album/0JGOiO34nwfUdDrD612dOp
```
The terminal will show:
```
Give this card a name (optional, press Enter to skip):
```
Type a name or press Enter. Then you will see:
```
Saving to AWS...
Success! Card 712894023651 is now linked to spotify:album:0JGOiO34nwfUdDrD612dOp
```

---

## Example: Playing a card

In bash terminal enter:
```
python3 pi/player.py
```
The terminal will show:
```
=== RFID Spotify Record Player ===
Ready! Scan a vinyl to play music.

Waiting for a card scan...
```
Tap your registered card. The terminal will show:
```
Card scanned! ID: 712894023651
Now playing: spotify:album:0JGOiO34nwfUdDrD612dOp
Waiting for a card scan...
```
Music starts playing through Raspotify. Tap a different card to switch albums instantly.

---

## Example: Card not registered yet

If you tap a card that has not been registered, the terminal will show:
```
Card scanned! ID: 999888777666
Error: No song found for card ID 999888777666. Register it first with register.py.
Waiting for a card scan...
```
The player keeps running and waits for the next scan. Nothing crashes.

---

## Supported Spotify link types

You can paste any of these when registering a card:
```
Track:    https://open.spotify.com/track/2vSLxBSZoK0eha4AuhZlXV
Album:    https://open.spotify.com/album/0JGOiO34nwfUdDrD612dOp
Playlist: https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M
```
The code converts them to a URI automatically. The ?si=... part at the end of share links is stripped automatically too.
