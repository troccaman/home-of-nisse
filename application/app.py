from flask import Flask, render_template, request, make_response
import requests
import json
from datetime import datetime, timedelta
import pandas as pd

app = Flask(__name__)

#####################################
# Scrolla till rad 97 för uppgiften #
#####################################

@app.route("/")
def index():
    """ Huvudsidan """

    return render_template("index.html", title="Home of Nisse")


@app.route("/om")
def about():
    """ Om Nisse-sidan """

    return render_template("om.html", title="Home of Nisse - Om")


@app.route("/kontakt")
def contact():
    """ Kontaktformulär """

    return render_template("kontakt.html", title="Home of Nisse - Kontakt")


@app.route("/roda_dagar")
def form():
    """ Formulär för röda dagar """

    return render_template("roda_dagar.html", title="Home of Nisse - Röda dagar")


@app.post("/api")
def api_post():
    """ Hämtar röda dagar från API:et baserat inmatad data i formuläret """

    year = request.form["year"]
    country_code = request.form["countrycode"]
    data_url = f"https://date.nager.at/api/v3/PublicHolidays/{year}/{country_code}"

    json_data = requests.get(data_url)
    data = json.loads(json_data.text)

    df = pd.DataFrame(data)
    headers = {"date": "Datum", "localName": "Helgdag"}
    df.rename(columns=headers, inplace=True)

    table_data = df.to_html(
        columns=["Datum", "Helgdag"],
        classes="table p-5 table-light",
        justify="left",
        index=False,
        border=0
    )
    return render_template("index.html", data=table_data)


@app.route("/handelser")
def incidents():
    """ Polisens händelser i Stockholm från RSS-flöde """
    data_url = "https://polisen.se/aktuellt/rss/stockholms-lan/handelser-rss---stockholms-lan/"
    resp = requests.get(data_url, timeout=10)
    resp.raise_for_status()

    df = pd.read_xml(resp.content, xpath="//item")
    df["pubDate"] = df["pubDate"].str.replace(r"\s\+\d{4}", "", regex=True)

    headers = {
        "description": "Beskrivning", 
        "link": "Länk", 
        "pubDate": "Publicerat",
    }
    df.rename(columns=headers, inplace=True)

    table_html = df.to_html(
        columns=["Beskrivning", "Länk", "Publicerat"],
        index=False,
        border=0,
        justify="left",
        render_links=True,
        classes="table p-5 table-light"
    )
    return render_template("handelser.html", table_html=table_html, title="Home of Nisse - Händelser")


@app.route("/elpriser")
def elpriser():
    """ Visar sidan med fyra formulär där man kan söka efter elpriser """

    return render_template("elpriser.html", title="Home of Nisse - Elpriser")


@app.post("/el_api")
def el_api():
    """ Hämtar elpriser från API:et baserat inmatad data i formuläret
    och visar datan i en tabell på startsidan."""
    
    # Hämtar inmatad data från formuläret
    year = request.form["year"]
    month = request.form["month"]
    day = request.form["day"]
    price = request.form["price"].upper()

    # Sätter cookies för att komma ihåg inmatad data i en timme
    resp = make_response()
    resp.set_cookie("year", year, max_age=3600)
    resp.set_cookie("month", month, max_age=3600)
    resp.set_cookie("day", day, max_age=3600)
    resp.set_cookie("price", price, max_age=3600)

    # Kontrollerar att datumet är giltigt. Om inte, visas felmeddelande
    try:
        selected_date = datetime(int(year), int(month), int(day))
    except ValueError:
        return render_template("index.html", data="<center>Ogiltigt datumformat. Försök igen.</center>")

    # Sätter gränser för hur tidigt och sent datumet får vara
    earliest_date = datetime(2022, 11, 1)
    latest_date = datetime.now() + timedelta(days=1)

    # Visar felmeddelande om datumet är utanför gränserna
    if not (earliest_date <= selected_date <= latest_date):
        return render_template(
            "index.html",
            data="<center>Datumet måste vara mellan <b>2022-11-01</b> och högst <b>1</b> dag framåt i tiden.</center>"
        )

    # Hämtar data från API:et
    data_url = f"https://www.elprisetjustnu.se/api/v1/prices/{year}/{month}-{day}_{price}.json"

    api_resp = requests.get(data_url, timeout=10)
    api_resp.raise_for_status()
    data = api_resp.json()

    # Gör om datan till en DataFrame med hjälp av pandas. Gör om tider till bara timmar och minuter
    df = pd.DataFrame(data)
    for c in ("time_start", "time_end"):
        if c in df.columns:
            df[c] = pd.to_datetime(df[c])
            df[c] = df[c].dt.strftime("%H:%M")

    # Rundar av priser och växelkurs till fyra decimaler
    for c in ("SEK_per_kWh", "EUR_per_kWh", "EXR"):
        if c in df.columns:
            df[c] = round(df[c], 4)

    # Dictionary för att byta kolumnnamn till svenska
    headers = {
        "time_start": "Starttid",
        "time_end": "Sluttid",
        "SEK_per_kWh": "Pris (SEK/kWh)",
        "EUR_per_kWh": "Pris (EUR/kWh)",
        "EXR": "Växelkurs",
        "area": "Elområde"
    }
    df.rename(columns=headers, inplace=True)

    # Skapar HTML-tabell av DataFrame och skickar med den till index.html
    table_data = df.to_html(classes="table p-5 table-light", justify="left", index=False, border=0)
    resp.set_data(render_template("index.html", title="Home of Nisse - Elpriser", data=table_data))
    return resp


@app.errorhandler(404)
def page_not_found(error):
    """ Visar en 404-sida om man försöker nå en sida som inte finns """
    
    return render_template("404.html", title="Home of Nisse - 404 Sidan kunde inte hittas"), 404


if __name__ == "__main__":
    app.run(debug=True)