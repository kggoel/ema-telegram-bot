import yfinance as yf
import requests
from flask import Flask, request

BOT_TOKEN = "8432535891:AAGJ5QZdCoGp3JFhOx1sEu-l0jpy1bUu48M"
CHAT_ID = "5706008010"

app = Flask(__name__)

def send(msg):
    requests.post(
        f"https://api.telegram.org/bot{8432535891:AAGJ5QZdCoGp3JFhOx1sEu-l0jpy1bUu48M}/sendMessage",
        data={"chat_id": CHAT_ID, "text": msg}
    )

def ema(prices, span):
    k = 2 / (span + 1)
    e = prices[0]
    for p in prices[1:]:
        e = p * k + e * (1 - k)
    return e

def run_scan():
    stocks = [
        "RELIANCE.NS","SBIN.NS","HDFCBANK.NS","ICICIBANK.NS","INFY.NS",
        "TCS.NS","LT.NS","AXISBANK.NS","ITC.NS","BAJFINANCE.NS"
    ]

    hits = []

    for s in stocks:
        try:
            df = yf.download(s, period="1y", interval="1d", progress=False)
            close = df["Close"].dropna().tolist()
            if len(close) < 210:
                continue

            prev = close[:-1]
            curr = close

            p10,p20,p50,p200 = ema(prev,10), ema(prev,20), ema(prev,50), ema(prev,200)
            c10,c20,c50,c200 = ema(curr,10), ema(curr,20), ema(curr,50), ema(curr,200)

            if (p10 < p20 < p50 < p200) and (c10 > c20 > c50 > c200):
                hits.append(s)
        except:
            pass

    if hits:
        send("EMA Golden Cross:\n" + "\n".join(hits))
    else:
        send("No EMA golden cross today.")

@app.route("/", methods=["POST"])
def webhook():
    data = request.json
    if "message" in data and data["message"].get("text") == "/start":
        send("Running EMA scan…")
        run_scan()
        send("Scan completed.")
    return "ok"

import time
print("Bot is running...")
while True:
    time.sleep(60)


