from application import app
from flask import Flask
import requests

app = Flask(__name__)

url = "http://127.0.0.1:5000"   # Adressen till Flask-servern som redan körs
client = app.test_client()      # Testklient för att testa Flask-applikationen direkt

# Testar att startsidan fungerar (med servern igång)
def test_index_html():
    resp = requests.get(url + "/")
    assert resp.status_code == 200

# Testar att sidan "elpriser" fungerar (med servern igång)
def test_elpriser_html():
    resp = requests.get(url + "/elpriser")
    assert resp.status_code == 200

# Testar att formuläret på sidan "elpriser" finns och har rätt fält (HTML-innehållet, servern igång)
def test_elpriser_form():
    resp = requests.get(url + "/elpriser")
    assert "year" and "month" and "day" and "price" in resp.text
    assert "<form" and "<button" in resp.text and 'method="post"' in resp.text

# Testar att API:et för elpriser fungerar med giltiga värden (app.py)
def test_el_api_valid_date():
    data = {"year": "2025", "month": "10", "day": "28", "price": "SE1"}
    resp = client.post("/el_api", data=data)
    assert resp.status_code

# Testar att API:et för elpriser hanterar ogiltiga värden (app.py)
def test_el_api_invalid_date():
    data = {"year": "2020", "month": "01", "day": "01", "price": "SE1"}
    resp = client.post("/el_api", data=data)
    assert resp.status_code

# Testar att 404-sidan fungerar (app.py)
def test_404_html():
    resp = client.get("/något-som-inte-finns")
    assert resp.status_code == 404