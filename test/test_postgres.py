
import psycopg2
import csv
import json
from datetime import datetime

# ============================================
# 1. CONNEXION À TA BASE POSTGRESQL LOCALE
# ============================================
print("🔌 Connexion à PostgreSQL...")

try:
    conn = psycopg2.connect(
        host="localhost",
        database="mentora_360",
        user="openpg",
        password=""
    )
    cursor = conn.cursor()
    print("✅ Connexion réussie !")
    
except Exception as e:
    print(f"❌ Erreur de connexion : {e}")
    exit()

# ============================================
# 2. LECTURE DU FICHIER CSV COMPLET
# ============================================
print("\n📂 Lecture du fichier test_data_complet.csv...")

try:
    with open('test_data.csv', 'r', encoding='utf-8') as fichier:
        lecteur = csv.reader(fichier)
        en_tete = next(lecteur)  # Lire l'en-tête
        print(f"Colonnes trouvées : {en_tete}")
        
        donnees = []
        for ligne in lecteur:
            # Conversion du metadata (string JSON -> objet Python)
            metadata = json.loads(ligne[7].replace("'", "\""))  # Correction des guillemets
            
            donnees.append((
                ligne[0],   # source
                ligne[1],   # source_id
                ligne[2],   # date_heure
                ligne[3],   # auteur_pseudonyme
                ligne[4],   # contenu_brut
                ligne[5],   # contenu_nettoye
                ligne[6],   # type_interaction
                json.dumps(metadata),  # metadata (converti en JSON string)
                ligne[8],   # sentiment
                float(ligne[9]) if ligne[9] else None,  # sentiment_score
                ligne[10],  # emotion
                ligne[11],  # categorie
                int(ligne[12]) if ligne[12] else None,  # score_risque
                ligne[13].lower() == 'true'  # traite_nlp (boolean)
            ))
    
    print(f"✅ {len(donnees)} lignes lues dans le CSV")
    
except Exception as e:
    print(f"❌ Erreur de lecture CSV : {e}")
    exit()

# ============================================
# 3. INSERTION DES DONNÉES DANS POSTGRESQL
# ============================================
print("\n💾 Insertion des données dans PostgreSQL...")

try:
    for data in donnees:
        cursor.execute("""
            INSERT INTO interactions 
            (source, source_id, date_heure, auteur_pseudonyme, contenu_brut, 
             contenu_nettoye, type_interaction, metadata, sentiment, 
             sentiment_score, emotion, categorie, score_risque, traite_nlp)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s, %s, %s, %s, %s, %s)
        """, data)
    
    conn.commit()
    print(f"✅ {len(donnees)} lignes insérées avec succès !")
    
except Exception as e:
    print(f"❌ Erreur d'insertion : {e}")
    conn.rollback()

# ============================================
# 4. VÉRIFICATION DES DONNÉES INSÉRÉES
# ============================================
print("\n🔍 Vérification des données...")

cursor.execute("SELECT COUNT(*) FROM interactions")
total = cursor.fetchone()[0]
print(f"📊 Nombre total d'interactions dans la base : {total}")

cursor.execute("""
    SELECT source, sentiment, COUNT(*) 
    FROM interactions 
    GROUP BY source, sentiment
    ORDER BY source, sentiment
""")
print("\n📈 Répartition par source et sentiment :")
for source, sentiment, count in cursor.fetchall():
    print(f"   - {source} / {sentiment} : {count}")

# Afficher un exemple de metadata
cursor.execute("""
    SELECT source, metadata 
    FROM interactions 
    WHERE metadata IS NOT NULL 
    LIMIT 1
""")
exemple = cursor.fetchone()
if exemple:
    print(f"\n🔍 Exemple de metadata pour {exemple[0]} :")
    print(f"   {exemple[1]}")

# ============================================
# 5. FERMETURE DE LA CONNEXION
# ============================================
cursor.close()
conn.close()
print("\n🔒 Connexion fermée.")