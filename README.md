# 🚜 Ferme Intelligente - Détection et Surveillance d'Animaux

## 📖 Description
**Ferme Intelligente** est un système de vidéosurveillance par intelligence artificielle conçu pour surveiller les enclos et les pâturages. Le projet utilise la vision par ordinateur en temps réel pour détecter les animaux, s'assurer qu'ils restent dans une zone de sécurité prédéfinie, et alerter instantanément les propriétaires en cas d'évasion.

## ✨ Fonctionnalités
- **Détection IA** : Reconnaissance de 5 types d'animaux (🐱 Chats, 🐶 Chiens, 🐄 Vaches, 🐑 Moutons, 🐎 Chevaux).
- **Zone de surveillance personnalisable** : Dessinez une "zone de sécurité" virtuelle.
- **Alertes instantanées** : Alertes sonores et indicateurs visuels (boîtes rouges) si un animal quitte la zone sécurisée.
- **Statistiques en temps réel** : Comptage en direct des animaux présents à l'intérieur et à l'extérieur de la zone.
- **Interface graphique complète** : Un tableau de bord moderne et intuitif pour gérer la surveillance.
- **Multi-modes** : 
  - 📷 **Mode image fixe** : Analysez des photos pré-existantes.
  - 🎥 **Mode vidéo/webcam** : Surveillez votre ferme en direct.

## 🛠️ Technologies Utilisées
- **Python 3.10+** : Langage principal.
- **YOLOv8 (Ultralytics)** : Modèle d'intelligence artificielle pour la détection d'objets.
- **OpenCV** : Traitement de l'image et manipulation des flux vidéo.
- **PyQt5** : Création de l'interface graphique (GUI) interactive.
- **Winsound** : Génération des alertes sonores (natif sur Windows).

## 🚀 Installation

Voici les étapes détaillées pour faire fonctionner le projet sur votre machine.

**1. Cloner le dépôt**
```bash
git clone https://github.com/votre-nom/ferme_intelligente.git
cd ferme_intelligente
```

**2. Créer et activer un environnement virtuel (Recommandé)**
```bash
python -m venv venv
# Sur Windows :
venv\Scripts\activate
# Sur Mac/Linux :
source venv/bin/activate
```

**3. Installer les dépendances**
```bash
pip install ultralytics opencv-python PyQt5
```

**4. Modèle YOLOv8**
Le modèle `yolov8n.pt` se téléchargera automatiquement lors de la première exécution du programme. Si vous souhaitez le télécharger manuellement, placez-le simplement à la racine du projet.

## 🎮 Utilisation

Une fois installé, lancez le tableau de bord avec la commande suivante :
```bash
python main.py
```

### Comment utiliser l'interface graphique :
- **Mode Webcam (Temps Réel)** : 
  Cliquez sur le bouton **"Démarrer la webcam"**. Le flux vidéo en direct s'affichera. Les statistiques et les alertes se mettront à jour en temps réel.
- **Mode Image Fixe** : 
  Cliquez sur le bouton **"Charger une image"** et sélectionnez une image (`.jpg`, `.png`). Le programme analysera la photo et vous affichera le résultat sans faire sonner l'alerte en boucle.
- **Quitter le programme** : 
  Fermez simplement la fenêtre avec la croix rouge, ou appuyez sur `Q` si une fenêtre de debug OpenCV s'ouvre.

### 📐 Comment modifier la zone de surveillance ?
Ouvrez le fichier `zone_manager.py` avec un éditeur de texte.
Modifiez la variable `ZONE` au début du fichier avec les coordonnées de votre choix :
```python
# Format: (x_haut_gauche, y_haut_gauche, x_bas_droit, y_bas_droit)
ZONE = (100, 100, 540, 380) 
```

## 📁 Structure des Fichiers

```text
ferme_intelligente/
│
├── main.py              # Point d'entrée, lance l'application PyQt5
├── gui.py               # Interface graphique et gestion des événements
├── detector.py          # Logique de l'IA (Chargement de YOLOv8)
├── zone_manager.py      # Définition et dessin de la zone de sécurité
├── stats.py             # Calcul et mise à jour des statistiques
├── log.txt              # Historique des détections (créé automatiquement)
└── ui/
    └── style.css        # Feuille de style (QSS) pour le thème sombre de l'interface
```

## 📸 Captures d'Écran

> *Ajoutez ici vos propres images en remplaçant les chemins !*

![Interface Principale](lien/vers/capture_interface.png)
*Le tableau de bord moderne avec le choix des modes.*

![Détection en action](lien/vers/capture_detection.png)
*Détection d'une vache hors de sa zone de sécurité.*

## 🔮 Améliorations Possibles
Ce projet est une excellente base, mais de nombreuses choses peuvent encore être ajoutées :
- 💾 **Sauvegarde des vidéos** : Enregistrer automatiquement un clip vidéo lors d'une alerte.
- 📧 **Alertes par email ou SMS** : Être notifié sur son téléphone lors d'une évasion.
- 📊 **Base de données** : Stocker l'historique des passages dans une base SQLite/MySQL pour des statistiques sur le long terme.
- 🌙 **Mode nuit avec infrarouge** : Intégrer un modèle entraîné sur des images thermiques.

## 📝 Auteur & Licence
**Auteur** : [Votre Nom]

Projet libre de droits et open-source. N'hésitez pas à le modifier et à l'améliorer !
