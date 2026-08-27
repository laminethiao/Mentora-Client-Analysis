from flask import Flask, request, jsonify
import requests
import json

app = Flask(__name__)

# CONFIGURATION - À MODIFIER AVEC TES VALEURS


# Ton Page Token 
PAGE_ACCESS_TOKEN = "IGAAMoGatawmNBZAGJVUjJMdDU0OUhTa0JTN1V1b05fRF94MmxHU0VMVmZAIVFhmUjU3OGotVk95X054TnlORXE4N0FrYko4ajZACcFNTdDJ6WVVwNjVyb3BhZAlpXR2lFNjJsQkg3dU80Q2I4U19VakNBSnVTMXpRT0ZAWaEZABdFc4SQZDZD"

# Le mot-clé qui déclenche l'envoi du message
KEYWORD = "Mentora"

# Le lien du formulaire d'inscription
FORM_URL = "https://mentoragroupe.com/#contact"

# Le token de vérification 
VERIFY_TOKEN = "mentora2026"

# FONCTION POUR ENVOYER UNE RÉPONSE PRIVÉE

def send_private_reply(comment_id, message_text):
    url = f"https://graph.facebook.com/v25.0/{comment_id}/private_replies"
    data = {
        "message": message_text,
        "access_token": PAGE_ACCESS_TOKEN
    }
    try:
        response = requests.post(url, data=data)
        print(f"📤 Réponse envoyée à {comment_id}: {response.status_code}")
        return response.json()
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return None

# 
# ENDPOINT DU WEBHOOK
@app.route('/webhook', methods=['GET', 'POST'])
def webhook():
    # GET : Vérification par Meta
    if request.method == 'GET':
        mode = request.args.get('hub.mode')
        token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        
        if mode and token and mode == 'subscribe' and token == VERIFY_TOKEN:
            print("✅ Webhook vérifié!")
            return challenge, 200
        else:
            return "Token invalide", 403
    
    # POST : Réception d'un événement
    elif request.method == 'POST':
        data = request.json
        print("📩 Webhook reçu!")
        print(json.dumps(data, indent=2))
        
        try:
            # Traitement pour Instagram
            entry = data.get("entry", [])[0]
            changes = entry.get("changes", [])[0]
            value = changes.get("value", {})
            
            comment_id = value.get("id")
            comment_text = value.get("text", "").lower()
               # LIGNE À AJOUTER POUR LE DEBUG
            print(f"🔍 Debug - comment_id: {comment_id}, comment_text: {comment_text}")
            
            if KEYWORD.lower() in comment_text and comment_id:
                message = f"Merci ! Voici le lien : {FORM_URL}"
                send_private_reply(comment_id, message)
                
        except Exception as e:
            print(f"⚠️ Erreur: {e}")
        
        return jsonify({"status": "ok"}), 200

if __name__ == '__main__':
    print("🚀 Serveur Flask sur http://localhost:5000")
    print(f"🔗 Webhook: http://localhost:5000/webhook")
    print(f"🔐 Verify token: {VERIFY_TOKEN}")
    app.run(port=5000, debug=True)