# Script "système d'essai" amélioré pour surveiller GendInfo
# Envoie automatiquement les nouveaux articles vers Discord

import requests
from bs4 import BeautifulSoup
import json
import os
import logging
from datetime import datetime

# ==========================
# CONFIGURATION
# ==========================
WEBHOOK_URL = "https://discord.com/api/webhooks/1500806420457852971/J9vfyUu8vIJOq1Ove2cfi-jf_U5NWHzyARgMok6xPf4CDd4KtuNysBQAgls05HoqNLeW"
URL = "https://www.gendarmerie.interieur.gouv.fr/gendinfo/actualites"
LAST_FILE = "last_article.json"
HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

# ==========================
# LOGS
# ==========================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ==========================
# RÉCUPÉRATION ARTICLE
# ==========================
def get_latest_article():
    try:
        response = requests.get(URL, headers=HEADERS, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Recherche du premier vrai article
        article = soup.find("a", href=True)

        if not article:
            logging.warning("Aucun article trouvé.")
            return None

        title = article.get_text(strip=True)
        link = article["href"]

        if not link.startswith("http"):
            link = "https://www.gendarmerie.interieur.gouv.fr" + link

        return {
            "title": title,
            "link": link,
            "date": datetime.now().isoformat()
        }

    except Exception as e:
        logging.error(f"Erreur récupération article : {e}")
        return None


# ==========================
# CHARGER DERNIER ARTICLE
# ==========================
def load_last_article():
    if os.path.exists(LAST_FILE):
        try:
            with open(LAST_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logging.error(f"Erreur lecture fichier : {e}")
    return None


# ==========================
# SAUVEGARDER
# ==========================
def save_last_article(article):
    try:
        with open(LAST_FILE, "w", encoding="utf-8") as f:
            json.dump(article, f, indent=4, ensure_ascii=False)
    except Exception as e:
        logging.error(f"Erreur sauvegarde fichier : {e}")


# ==========================
# ENVOI DISCORD
# ==========================
def send_to_discord(article):
    data = {
        "username": "GendInfo Bot",
        "embeds": [
            {
                "title": article["title"],
                "url": article["link"],
                "description": "🚨 Nouvel article GendInfo disponible",
                "color": 3447003,
                "footer": {
                    "text": "Surveillance automatique Gendarmerie"
                }
            }
        ]
    }

    try:
        response = requests.post("https://discord.com/api/webhooks/1500806420457852971/J9vfyUu8vIJOq1Ove2cfi-jf_U5NWHzyARgMok6xPf4CDd4KtuNysBQAgls05HoqNLeW", json=data, timeout=10)

        if response.status_code in [200, 204]:
            logging.info("Article envoyé sur Discord.")
        else:
            logging.error(f"Erreur Discord : {response.status_code}")

    except Exception as e:
        logging.error(f"Erreur envoi Discord : {e}")


# ==========================
# PROGRAMME PRINCIPAL
# ==========================
def main():
    logging.info("Vérification des actualités GendInfo...")

    latest = get_latest_article()

    if not latest:
        return

    last = load_last_article()

    # Si nouvel article
    if not last or latest["link"] != last["link"]:
        logging.info("Nouvel article détecté.")
        send_to_discord(latest)
        save_last_article(latest)
    else:
        logging.info("Aucun nouvel article.")


# ==========================
# LANCEMENT
# ==========================
if __name__ == "__main__":
    main()