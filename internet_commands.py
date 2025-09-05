# internet_commands.py
import webbrowser
import requests
from bs4 import BeautifulSoup

# === GOOGLE SEARCH ===
def search_google(query):
    if not query:
        return "No search query provided."
    # langsung buka browser
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    webbrowser.open(url)
    return f"Searching Google for '{query}'"

# === CUACA (OpenWeatherMap API) ===
def get_weather(city):
    API_KEY = "5ceae529b848b3e055f07439920b53b0"
    if not city:
        city = "Toraja"
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&lang=id&units=metric"
    try:
        response = requests.get(url)
        data = response.json()
        if data.get("cod") != 200:
            return f"Gagal mengambil data cuaca untuk {city}."
        weather = data["weather"][0]["description"]
        temp = data["main"]["temp"]
        return f"Cuaca di {city}: {weather}, suhu {temp}°C."
    except:
        return "Terjadi kesalahan saat mengambil data cuaca."

# === BERITA CNN INDONESIA ===
def get_news():
    url = "https://www.cnnindonesia.com/nasional"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, "html.parser")
        news = []
        for item in soup.find_all("h2", class_="title", limit=5):
            news.append(item.get_text(strip=True))
        if news:
            return "Berita terbaru:\n" + "\n".join(news)
        else:
            return "Tidak ada berita saat ini."
    except:
        return "Gagal mengambil berita."
