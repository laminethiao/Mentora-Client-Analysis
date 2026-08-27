#  Mentora 360 – Costumer Setiment & BI Dashbord 


##  Présentation du Projet
Ce projet a été réalisé dans le cadre de mon **Projet de Fin d'Études (PFE) / Stage d'Ingénieur** chez **Mentora Groupe**. 

L'objectif principal est de concevoir et déployer une pipeline complète de **Data Science & Business Intelligence** pour la collecte, le traitement automatique du langage naturel (NLP) des données d'interactions, et la restitution sous forme de tableaux de bord décisionnels interactifs.

---

## Structure du Dépôt GitHub

Le projet est organisé selon la structure de dossiers suivante :

```text
.
├── 📄 README.md           <-- Documentation principale du projet
├── 📥 ingestion/          <-- Scripts Python & Notebooks de collecte de données (Scraping/API)
├── 🔤 NLP/                <-- Modèles & Scripts de traitement du texte (Analyse de Sentiment & Scoring Risque)
├── 🗄️ base de donnee/    <-- Données brutes, nettoyées et scripts SQL/Base de données
├── 📊 power BI/           <-- Fichier source Power BI (.pbix) du tableau de bord
├── 🧪 tests/              <-- Scripts d'expérimentation, notebooks de test et prototypage
└── 📑 document/          <-- Rapport de PFE / Stage complet et Documentation Technique


 Présentation du Tableau de Bord Power BI
 
Le fichier Mentora_360_Dashbord_Lamine.pbix (situé dans le dossier power BI/) est structuré en 4 pages d'analyse :

Page Accueil & Vue d'Ensemble Technique : Synthèse du volume de données, accuracy du modèle NLP, NPS estimé et KPIs globaux.

Page 1 – Vue d'Ensemble (Pilotage Stratégique) : Indicateurs pour la direction sur la santé globale de la marque et la tendance des sentiments.

Page 2 – Performance des Canaux : Analyse comparative des réseaux sociaux pour piloter les stratégies marketing.

Page 3 – Gestion des Risques & Alertes : Système de détection des signaux faibles et d'alertes pour l'équipe IT et support technique.

💡 Pour consulter le dashboard, téléchargez le fichier .pbix et ouvrez-le gratuitement dans Power BI Desktop.

🛠️ Stack Technique
Infrastructures & Ingestion : Python (Scraping, APIs), SQL

Data Science & NLP : Python, Pandas, NLP (Analyse de Sentiments )

Business Intelligence : Power BI, DAX, Modélisation relationnelle en étoile

Versionning : Git & GitHub

👤 Auteur & Contact
Lamine THIAO

Élève Ingénieur en Data Science & Business Intelligence – ISMAGI

Projet réalisé en collaboration avec Mentora Groupe

###  Vos dernières commandes Git pour finaliser :

1. Ajoute tous les fichiers :
   ```bash
   git add .

   git commit -m "Finalisation du projet Mentora 360 : ajouts des sous-dossiers, dashboard Power BI, scripts NLP, rapport PFE et README"

   git push origin main





   ---

## 🤖 Modèles NLP & Performances

Dans le cadre de ce projet, deux modèles NLP ont été développés et entraînés pour analyser les interactions clients :

1. **Modèle d'Analyse de Sentiments :** Classification des retours utilisateurs (Positif, Négatif, Neutre,bug).
2. **Modèle de Détection des Émotions :** Identification des émotions clés (Joie, Colère, Frustration, Tristesse, etc.) pour le scoring de risque.

### 📊 Métriques & Évaluation
Le fichier CSV contenant l'ensemble des métriques d'évaluation des modèles (Accuracy, Precision, Recall, F1-Score) est disponible dans le dossier `NLP/` du dépôt :
* 📄 [`NLP/metrics_evaluation.csv`](./NLP/) *(Remplacer si le nom du fichier diffère)*

### 📦 Téléchargement des Modèles Entraînés
En raison de la limite de taille imposée par GitHub (> 100 Mo), les poids complets des deux modèles (`Sentiment` & `Emotion`) ont été compressés et hébergés sur Google Drive :

👉 **[📥 Télécharger l'archive des Modèles NLP (ZIP)](https://drive.google.com/file/d/1gce6KaVDasHo7xJeUVLM7r4BmJO_hsSx/view?usp=sharing)**

> **Instructions d'installation :**
> 1. Téléchargez l'archive `.zip` via le lien ci-dessus.
> 2. Décompressez son contenu directement dans le dossier `NLP/` à la racine du projet.
> 3. Exécutez le script ou notebook de prédiction pour utiliser les modèles entraînés en local.