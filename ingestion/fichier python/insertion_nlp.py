import csv
import psycopg2
from datetime import datetime

# ==========================================
# 1. CONFIGURATION BASE DE DONNÉES LOCAL
# ==========================================
DB_CONFIG = {
    "dbname": "mentora_360",
    "user": "openpg",
    "password": "",  # Ton mot de passe si existant
    "host": "localhost",
    "port": 5432
}

CSV_FILE = "mentora_360_interactions_nlp.csv"

# Connexion à PostgreSQL
try:
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    print("🐘 Connexion à PostgreSQL réussie !")
except Exception as e:
    print(f"❌ Erreur de connexion à PostgreSQL : {e}")
    exit()

# Requête SQL avec 'date_publication_post'
insert_query = """
INSERT INTO interactions (
    source, source_id, auteur_pseudonyme, type_interaction, metadata,
    id_publication, id_parent, date_publication_post, date_heure,
    contenu_brut, contenu_nettoye, sentiment, sentiment_score, 
    categorie, score_risque, emotion, traite_nlp
) VALUES (
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
);
"""

# ==========================================
# 2. LECTURE DU CSV ET INJECTION EN BDD
# ==========================================
total_inserted = 0

print(f"\n📂 Lecture du fichier complet '{CSV_FILE}'...")

try:
    # Vidage propre de la table
    cursor.execute("TRUNCATE TABLE interactions RESTART IDENTITY;")
    print("🧹 Table 'interactions' vidée pour réinjection propre.")

    with open(CSV_FILE, mode='r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f, delimiter=';')
        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        for row in reader:
            source = row.get('source')
            source_id = row.get('source_id') if row.get('source_id') else None
            auteur = row.get('auteur_pseudonyme') if row.get('auteur_pseudonyme') else None
            type_interaction = row.get('type_interaction') if row.get('type_interaction') else None
            metadata = row.get('metadata') if row.get('metadata') else None
            id_pub = row.get('id_publication') if row.get('id_publication') else None
            id_parent = row.get('id_parent') if row.get('id_parent') else None
            date_pub = row.get('date_publication_post') if row.get('date_publication_post') else None  # <--- MODIFIÉ ICI
            
            contenu_brut = row.get('contenu_brut') if row.get('contenu_brut') else row.get('contenu_nettoye')
            contenu_nettoye = row.get('contenu_nettoye')
            sentiment = row.get('sentiment')
            sentiment_score = float(row.get('sentiment_score')) if row.get('sentiment_score') else None
            categorie = row.get('categorie')
            score_risque = float(row.get('score_risque')) if row.get('score_risque') else None
            emotion = row.get('emotion')
            
            traite_nlp_raw = str(row.get('traite_nlp')).lower()
            traite_nlp = traite_nlp_raw in ['true', '1', 't']

            cursor.execute(insert_query, (
                source,
                source_id,
                auteur,
                type_interaction,
                metadata,
                id_pub,
                id_parent,
                date_pub,
                now_str,
                contenu_brut,
                contenu_nettoye,
                sentiment,
                sentiment_score,
                categorie,
                score_risque,
                emotion,
                traite_nlp
            ))
            
            total_inserted += 1

    conn.commit()

    print("\n==========================================")
    print(f"✅ Injection réussie ! {total_inserted} lignes insérées avec toutes leurs métadonnées.")
    print("==========================================")

except Exception as e:
    conn.rollback()
    print(f"❌ Erreur lors de l'injection : {e}")

finally:
    cursor.close()
    conn.close()
    print("🔒 Connexion PostgreSQL fermée proprement.")