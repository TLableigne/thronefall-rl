# Thronefall RL

Agent d'apprentissage par renforcement (RL) **hiérarchique Jour / Nuit** conçu pour apprendre à jouer à un jeu de stratégie et de défense de vagues (type *Thronefall*) sous **Linux (Arch Linux / Wayland)** avec accélération **AMD ROCm**.

---

## Concept du projet

Le jeu alterne deux phases aux dynamiques radicalement différentes, modélisées ici par une architecture à deux niveaux :

1. **Phase Jour — `DayStrategist` (haut niveau)** :
   - Gestion de l'économie (or, rendement des bâtiments).
   - Placement et amélioration des défenses, casernes et structures économiques.
   - Décision du moment optimal pour déclencher la vague nocturne.
2. **Phase Nuit — `NightFighter` (bas niveau / temps réel)** :
   - Contrôle direct du héros (déplacements, positionnement, esquive).
   - Déclenchement des capacités actives et soutien des défenses face aux vagues ennemies.

### Exécution sous Linux / Wayland

Pour garantir une capture vidéo fiable et une injection d'entrées compatible Wayland sans dépendre de X11 pur :

- **Gamescope** isole le jeu dans un compositeur dédié à résolution fixe et expose une fenêtre exploitable par `mss` via XWayland.
- **`evdev` (`uinput`)** crée un périphérique virtuel clavier/souris au niveau du noyau Linux, permettant d'envoyer des actions directement au jeu sous Wayland et Gamescope.
- **Gymnasium + Stable-Baselines3 + PyTorch (ROCm)** assurent la boucle d'entraînement RL accélérée sur GPU AMD.

---

## Architecture des dossiers

```text
thronefall-rl/
├── configs/                # Fichiers de configuration YAML (hyperparamètres, résolutions, touches)
│   └── .gitkeep
├── models/                 # Modèles entraînés sauvegardés (ignorés par Git : *.pt, *.zip)
│   └── .gitkeep
├── src/
│   ├── __init__.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── day_strategist.py   # Agent stratégique de la phase Jour
│   │   └── night_fighter.py    # Agent tactique temps réel de la phase Nuit
│   ├── env/
│   │   ├── __init__.py
│   │   └── game_env.py         # Environnement Gymnasium (capture + entrées + récompenses)
│   └── utils/
│       ├── __init__.py
│       ├── screen_capture.py   # Capture d'écran rapide via mss + prétraitement OpenCV
│       └── virtual_input.py    # Injection clavier/souris Wayland via evdev/UInput
├── .gitignore
├── README.md
└── requirements.txt
```

---

## Prérequis système (Arch Linux / Wayland / AMD ROCm)

### 1. Paquets système

Assurez-vous que `gamescope` et la pile ROCm sont installés :

```bash
sudo pacman -S gamescope rocminfo rocm-hip-sdk
```

### 2. Permissions `/dev/uinput` pour `evdev`

L'injection d'entrées virtuelles nécessite l'accès à `/dev/uinput` :

```bash
# Charger le module noyau (et le rendre persistant au démarrage)
sudo modprobe uinput
echo "uinput" | sudo tee /etc/modules-load.d/uinput.conf

# Ajouter l'utilisateur au groupe input et configurer la règle udev
sudo usermod -aG input "$USER"
echo 'KERNEL=="uinput", GROUP="input", MODE="0660"' | sudo tee /etc/udev/rules.d/99-uinput.rules
sudo udevadm control --reload-rules && sudo udevadm trigger
```

*(Reconnectez votre session après l'ajout au groupe `input`.)*

---

## Installation

### 1. Créer et activer l'environnement virtuel

> **Note Python / PyTorch ROCm** : vérifiez la compatibilité de votre version de Python avec les wheels PyTorch ROCm (ou utilisez Python 3.12 via `pyenv`/`uv`, ou le paquet Arch `python-pytorch-rocm` avec `--system-site-packages`).

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
```

### 2. Installer PyTorch (ROCm) et les dépendances

Installez PyTorch avec l'index ROCm (adaptez `rocm6.2` à votre version de ROCm installée), puis le reste des paquets :

```bash
pip install torch --index-url https://download.pytorch.org/whl/rocm6.2
pip install -r requirements.txt
```

### 3. Vérifier la détection du GPU AMD

```bash
python -c "import torch; print('ROCm/CUDA disponible :', torch.cuda.is_available()); print('GPU :', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'Aucun')"
```

---

## Utilisation rapide

### Lancer le jeu dans Gamescope (résolution fixe)

```bash
gamescope -W 1280 -H 720 -r 60 -- <commande_lancement_jeu>
```

### Suivre l'entraînement avec TensorBoard

```bash
tensorboard --logdir runs
```
