import os
import requests
import json
import psycopg2
from psycopg2.extras import Json
from datetime import datetime
import time

# ==========================================
# 1. GESTION DYNAMIQUE DU TOKEN TIKTOK (OAUTH2)
# ==========================================
def get_valid_access_token():
    """
    Récupère un ACCESS_TOKEN valide :
    1. Si TIKTOK_ACCESS_TOKEN existe dans l'environnement, on l'utilise directement.
    2. Sinon, on utilise REFRESH_TOKEN avec CLIENT_KEY et CLIENT_SECRET pour régénérer un token.
    3. En secours local, on bascule sur le token statique de développement.
    """
    # 1. Directement depuis les secrets/variables d'environnement
    access_token = os.getenv("TIKTOK_ACCESS_TOKEN")
    if access_token:
        print("🔑 Utilisation du TIKTOK_ACCESS_TOKEN fourni par l'environnement.")
        return access_token

    # 2. Régénération via Refresh Token (Automatique pour GitHub Actions)
    client_key = os.getenv("TIKTOK_CLIENT_KEY")
    client_secret = os.getenv("TIKTOK_CLIENT_SECRET")
    refresh_token = os.getenv("TIKTOK_REFRESH_TOKEN")

    if client_key and client_secret and refresh_token:
        print("🔄 Tentative de rafraîchissement du token via le Refresh Token...")
        url = "https://open.tiktokapis.com/v2/oauth/token/"
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        payload = {
            "client_key": client_key,
            "client_secret": client_secret,
            "grant_type": "refresh_token",
            "refresh_token": refresh_token
        }
        try:
            res = requests.post(url, headers=headers, data=payload, timeout=10)
            if res.status_code == 200:
                data = res.json()
                new_token = data.get("access_token") or data.get("data", {}).get("access_token")
                if new_token:
                    print("✅ Nouveaux Access Token généré avec succès via OAuth2 !")
                    return new_token
            print(f"⚠️ Échec OAuth2 ({res.status_code}): {res.text}")
        except Exception as e:
            print(f"⚠️ Exception lors du renouvellement OAuth2: {e}")

    # 3. Valeur de secours par défaut (Pour tes tests en local)
    print("ℹ️ Utilisation du token statique par défaut pour l'environnement local.")
    return "act.0OweyG6EWHoezdwOHxPE53tLb7guz7lZlH3gn9aH7p0Gc1tZxpe7yEGawZed!5563.s1"

# Initialisation du Token
TIKTOK_ACCESS_TOKEN = get_valid_access_token()

# ==========================================
# 2. CONFIGURATION DE LA BASE DE DONNÉES
# ==========================================
DB_CONFIG = {
    "dbname": os.getenv("DB_NAME", "mentora_360"),
    "user": os.getenv("DB_USER", "openpg"),
    "password": os.getenv("DB_PASSWORD", ""),
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432")
}

# Connexion à PostgreSQL
try:
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    print("🐘 Connexion à PostgreSQL réussie pour TikTok !")
except Exception as e:
    print(f"❌ Erreur de connexion à PostgreSQL : {e}")
    exit(1)

# Requête SQL standardisée (9 colonnes)
insert_query = """
INSERT INTO interactions (
    source, source_id, date_heure, auteur_pseudonyme, contenu_brut, 
    type_interaction, metadata, id_publication, id_parent
) VALUES (
    %s, %s, %s, %s, %s, %s, %s, %s, %s
)
ON CONFLICT (source, source_id) DO NOTHING;
"""

# ==========================================
# 3. RÉCUPÉRATION DE TOUTES LES VIDÉOS TIKTOK
# ==========================================
print("\n🎵 Extraction de la liste des vidéos TikTok...")
video_list_url = "https://open.tiktokapis.com/v2/video/list/"
headers_api = {
    "Authorization": f"Bearer {TIKTOK_ACCESS_TOKEN}",
    "Content-Type": "application/json"
}
video_params = {"fields": "id,title,share_url,like_count,comment_count,create_time"}

all_videos = []
cursor_api = None
has_more_api = True

while has_more_api:
    payload = {"max_count": 20}
    if cursor_api:
        payload["cursor"] = cursor_api

    res = requests.post(video_list_url, headers=headers_api, params=video_params, json=payload)
    if res.status_code == 200:
        res_json = res.json()
        data = res_json.get("data", {})
        videos = data.get("videos", [])
        all_videos.extend(videos)
        
        has_more_api = data.get("has_more", False)
        cursor_api = data.get("cursor", None)
    else:
        print(f"❌ Erreur lors de la récupération des vidéos: {res.status_code}")
        break

print(f"✅ {len(all_videos)} vidéos TikTok récupérées au total.")

# Map pour retrouver la date de publication de la vidéo
video_pub_dates = {v["id"]: v.get("create_time") for v in all_videos if "id" in v}

# ==========================================
# 4. SCRAPING ET INJECTION DES COMMENTAIRES
# ==========================================
total_tiktok_inserted = 0

print("\n💬 Récupération et Ingestion des commentaires TikTok dans 'interactions'...")

headers_web = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*"
}

for idx, video in enumerate(all_videos, start=1):
    video_id = video.get("id")
    if not video_id:
        continue
        
    cursor_comments = 0
    has_more_comments = True
    
    while has_more_comments:
        comments_url = f"https://www.tiktok.com/api/comment/list/?aid=1988&aweme_id={video_id}&count=50&cursor={cursor_comments}"
        
        try:
            response = requests.get(comments_url, headers=headers_web, timeout=10)
            if response.status_code == 200:
                res_data = response.json()
                raw_comments = res_data.get("comments", [])
                
                if not raw_comments:
                    break
                    
                for c in raw_comments:
                    comment_id = str(c.get("cid"))
                    auteur = c.get("user", {}).get("nickname") or c.get("user", {}).get("unique_id") or "Utilisateur TikTok"
                    
                    # Contenu textuel
                    contenu_text = c.get("text", "").strip()
                    if not contenu_text:
                        contenu_text = "[Émoji/Contenu visuel]"

                    # Conversion Date Timestamp Unix -> Datetime ISO
                    raw_timestamp = c.get("create_time")
                    date_heure_iso = datetime.fromtimestamp(raw_timestamp).strftime('%Y-%m-%d %H:%M:%S') if raw_timestamp else None

                    # Formatage des Métadonnées JSONB
                    meta_dict = {
                        "like_count": c.get("digg_count", 0),
                        "reply_comment_total": c.get("reply_comment_total", 0),
                        "user_id": c.get("user", {}).get("uid"),
                        "video_create_time": datetime.fromtimestamp(video_pub_dates[video_id]).strftime('%Y-%m-%d %H:%M:%S') if video_pub_dates.get(video_id) else None
                    }

                    # Type d'interaction (Principal vs Réponse)
                    reply_id = c.get("reply_id", "0")
                    id_parent = reply_id if reply_id != "0" else None
                    type_interaction = 'Reponse' if id_parent else 'Principal'

                    # INJECTION DANS POSTGRESQL (9 colonnes exactes)
                    cursor.execute(insert_query, (
                        'TikTok',               # source
                        comment_id,             # source_id
                        date_heure_iso,         # date_heure
                        auteur,                 # auteur_pseudonyme
                        contenu_text,           # contenu_brut
                        type_interaction,       # type_interaction
                        Json(meta_dict),        # metadata
                        video_id,               # id_publication
                        id_parent               # id_parent
                    ))
                    
                    total_tiktok_inserted += cursor.rowcount

                has_more_comments = res_data.get("has_more", 0) == 1
                cursor_comments = res_data.get("cursor", 0)
                time.sleep(0.3)
            else:
                break
        except Exception as e:
            print(f"❌ Erreur scraping vidéo {video_id}: {e}")
            break

# Validations des modifications dans PostgreSQL
conn.commit()

print("\n==========================================")
print(f"✅ Terminé ! {total_tiktok_inserted} lignes traitées/insérées pour TikTok.")
print("==========================================")

# Fermeture
cursor.close()
conn.close()
print("🔒 Connexion PostgreSQL fermée proprement.")