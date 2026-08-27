import requests
import json
import psycopg2
from psycopg2.extras import Json

# ==========================================
# 1. CONFIGURATION DES API & BASE DE DONNÉES
# ==========================================
PAGE_ID = "977465228775930"
INSTAGRAM_ID = "17841478165079644"
BRUT_TOKEN = "EAANu63Q4nkoBRuZBZBh9N16UCpHXwmIzjfCSxp1DZA7E77mx9arom80DqrAPCzyVlrjRfAtkZAOwhWEeu9lUp3gJbgGa0ZCIOqtI6gJKH0PdkzRewuiUDagUJmbVB54ma3MYJS3sHZBIVL5b1niz0YlcZAtd9GKBFIRu4CRycEZCYEgsdcthK8vRHkyZCQjTJVbsDTwZDZD" 
TOKEN_SYSTEM_USER = BRUT_TOKEN.strip()

DB_CONFIG = {
    "dbname": "mentora_360",
    "user": "openpg",
    "password": "",
    "host": "localhost"
}

# ==========================================
# 2. GÉNÉRATION DU TOKEN DE PAGE FACEBOOK
# ==========================================
print("🔑 Génération du Token de Page pour Facebook...")
url_page_token = f"https://graph.facebook.com/v25.0/{PAGE_ID}"
params_page_token = {"fields": "access_token", "access_token": TOKEN_SYSTEM_USER}

TOKEN_FACEBOOK_PAGE = None
response_token = requests.get(url_page_token, params=params_page_token)
if response_token.status_code == 200:
    TOKEN_FACEBOOK_PAGE = response_token.json().get("access_token")
    print("✅ Token de Page généré avec succès.")
else:
    print("❌ Impossible de générer le Token de Page.", response_token.json())


# Connexion à PostgreSQL locale
try:
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    print("🐘 Connexion à PostgreSQL réussie !")
except Exception as e:
    print(f"❌ Erreur de connexion à PostgreSQL : {e}")
    exit()

# Requête SQL : Exactement 9 colonnes cibles explicites pour 9 %s
# Requête SQL nettoyée de tout commentaire pour éviter les conflits psycopg2
insert_query = """
INSERT INTO interactions (
    source, source_id, date_heure, auteur_pseudonyme, contenu_brut, 
    type_interaction, metadata, id_publication, id_parent
) VALUES (
    %s, %s, %s, %s, %s, %s, %s, %s, %s
)
ON CONFLICT (source, source_id) DO NOTHING;
"""

total_fb_inserted = 0
total_ig_inserted = 0

# ==========================================
# 3. EXTRACTION & INJECTION FACEBOOK
# ==========================================
if TOKEN_FACEBOOK_PAGE:
    print("\n📘 Extraction et injection des données Facebook...")
    url_fb = f"https://graph.facebook.com/v25.0/{PAGE_ID}/feed"
    
    params_fb = {
        "fields": "id,created_time,message,comments.filter(stream).limit(100){message,from,created_time,replies{message,from,created_time}}",
        "access_token": TOKEN_FACEBOOK_PAGE,
        "limit": 50
    }

    while url_fb:
        response = requests.get(url_fb) if "access_token" in url_fb else requests.get(url_fb, params=params_fb)
        
        if response.status_code == 200:
            data = response.json()
            for post in data.get("data", []):
                post_id = post.get("id")
                date_publication = post.get("created_time") 
                
                if "comments" in post:
                    comments_data = post["comments"]
                    while comments_data and "data" in comments_data:
                        for comment in comments_data["data"]:
                            comment_id = comment.get("id")
                            auteur = comment.get("from", {}).get("name", "Utilisateur Facebook")
                            meta_dict = {"date_publication_post": date_publication}
                            
                            # 9 paramètres (Principal)
                            cursor.execute(insert_query, (
                                'Facebook', comment_id, comment.get("created_time"),
                                auteur, comment.get("message"), 'Principal', Json(meta_dict),
                                post_id, None
                            ))
                            total_fb_inserted += cursor.rowcount
                            
                            # Gestion des Réponses (Replies)
                            if "replies" in comment:
                                for reply in comment["replies"]["data"]:
                                    reply_auteur = reply.get("from", {}).get("name", "Utilisateur Facebook")
                                    
                                    # 9 paramètres (Réponse)
                                    cursor.execute(insert_query, (
                                        'Facebook', reply.get("id"), reply.get("created_time"),
                                        reply_auteur, reply.get("message"), 'Reponse', Json(meta_dict),
                                        post_id, comment_id
                                    ))
                                    total_fb_inserted += cursor.rowcount
                        
                        next_comments_url = comments_data.get("paging", {}).get("next")
                        comments_data = requests.get(next_comments_url).json() if next_comments_url else None
            
            url_fb = data.get("paging", {}).get("next")
        else:
            print(f"❌ Erreur Facebook: {response.status_code}")
            url_fb = None

    conn.commit()
    print(f"✅ Terminé ! {total_fb_inserted} lignes traitées/insérées pour Facebook.")


# ==========================================
# 4. EXTRACTION & INJECTION INSTAGRAM
# ==========================================

print("\n📸 Extraction et injection des données Instagram...")
url_ig = f"https://graph.facebook.com/v25.0/{INSTAGRAM_ID}/media"

params_ig = {
    "fields": "id,timestamp,caption,comments.limit(100){text,timestamp,username,replies{text,timestamp,username}}",
    "access_token": TOKEN_SYSTEM_USER,
    "limit": 50  
}

while url_ig:
    response = requests.get(url_ig) if "access_token" in url_ig else requests.get(url_ig, params=params_ig)

    if response.status_code == 200:
        data = response.json()
        for media in data.get("data", []):
            media_id = media.get("id")
            date_publication = media.get("timestamp")
            
            if "comments" in media:
                comments_data = media["comments"]
                while comments_data and "data" in comments_data:
                    for comment in comments_data["data"]:
                        comment_id = comment.get("id")
                        auteur = comment.get("username", "Utilisateur Instagram")
                        
                        # SÉCURITÉ : Si le texte est absent ou NULL, on met une chaîne par défaut
                        contenu_commentaire = comment.get("text")
                        if not contenu_commentaire:
                            contenu_commentaire = "[Média/Émoji non textuel]"
                        
                        meta_dict = {
                            "date_publication_post": date_publication,
                            "media_caption": media.get("caption", "")
                        }
                        
                        # Injection Commentaire Principal
                        cursor.execute(insert_query, (
                            'Instagram', comment_id, comment.get("timestamp"),
                            auteur, contenu_commentaire, 'Principal', Json(meta_dict),
                            media_id, None
                        ))
                        total_ig_inserted += cursor.rowcount
                        
                        # Gestion des Réponses (Replies)
                        if "replies" in comment:
                            for reply in comment["replies"]["data"]:
                                reply_auteur = reply.get("username", "Utilisateur Instagram")
                                
                                # SÉCURITÉ : Idem pour les réponses
                                contenu_reponse = reply.get("text")
                                if not contenu_reponse:
                                    contenu_reponse = "[Média/Émoji non textuel]"
                                
                                # Injection Réponse
                                cursor.execute(insert_query, (
                                    'Instagram', reply.get("id"), reply.get("timestamp"),
                                    reply_auteur, contenu_reponse, 'Reponse', Json(meta_dict),
                                    media_id, comment_id
                                ))
                                total_ig_inserted += cursor.rowcount
                    
                    next_comments_url = comments_data.get("paging", {}).get("next")
                    comments_data = requests.get(next_comments_url).json() if next_comments_url else None

        url_ig = data.get("paging", {}).get("next")
    else:
        print(f"❌ Erreur Instagram: {response.status_code}")
        url_ig = None

conn.commit()
print(f"✅ Terminé ! {total_ig_inserted} lignes traitées/insérées pour Instagram.")
# Fermeture des connexions
cursor.close()
conn.close()
print("\n🔒 Connexions PostgreSQL fermées proprement. Pipeline fini !")