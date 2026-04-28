
# --------------------------
# Importation des librairies
# --------------------------

import pygame
import random
import math
import os

# -----------------------
# Constantes du programme
# -----------------------

# ----- Taille de la fenêtre
LARGEUR = 900
HAUTEUR = 600

# ----- Images par seconde
FPS_MENU = 60
FPS_JEU = 40

# ----- Tailles d'objets
TAILLE_VAISSEAU = 60
TAILLE_ASTEROIDE = 40
TAILLE_FLAMME = 60
TAILLE_BOUCLIER = 40

# ----- Vitesse du vaisseau (déplacement vertical)
VITESSE_VAISSEAU = 4

# ----- Tunnel (représenté par segments verticaux)
LARGEUR_TUNNEL = 260
SEGMENT = 40            # largeur d'un segment du tunnel (en pixels)
TUNNEL_MIN_Y = 40       # marge min en haut/bas
TUNNEL_MAX_DELTA = 15   # variation aléatoire max entre deux segments

# ----- Carburant
CARBURANT_MAX = 100.0
REMPLISSAGE_CARBURANT = 25.0

# Consommations (selon mode vitesse)
CONSOMMATION_NORMALE = 0.05
CONSOMMATION_ACCELEREE = 0.1
CONSOMMATION_RALENTIE = 0.01

# Vitesses du tunnel (selon mode)
VITESSE_NORMALE = 2
VITESSE_ACCELEREE = 4
VITESSE_RALENTIE = 0.5

# ----- Bouclier
DUREE_BOUCLIER = 15000  # en millisecondes (15 secondes)

# ----- Laser : recharge + tirs "projectiles"
DUREE_LASER = 1500      # (non utilisé directement ici, conservé)
LASER_RECHARGE = 0.5
LASER_SEUIL_ACTIVATION = 30.0

LASER_COUT_TIR = 10.0
LASER_TIR_VITESSE = 12
LASER_TIR_RAYON = 4
LASER_COOLDOWN_MS = 120

# ----- Probabilités de spawn (tirage aléatoire)
PROBA_ASTEROIDE_SUR_100 = 3
PROBA_FLAMME_SUR_200 = 2
PROBA_CARB_SUR_300 = 2
PROBA_CADEAU_SUR_600 = 2

# ----- Vies
VIES_MAX = 5

# ----- Couleurs (RGB)
NOIR = (5, 5, 15)
BLANC = (255, 255, 255)
ROUGE = (255, 80, 80)
VERT = (80, 255, 80)
JAUNE = (255, 230, 120)
ORANGE = (255, 150, 50)
CYAN = (120, 255, 230)
VIOLET = (180, 120, 255)
ROSE = (255, 100, 180)
BLEU_CIEL = (100, 200, 255)
BLEU_NEON = (0, 200, 255)
INDIGO = (75, 0, 130)
GRIS_INPUT = (80, 80, 120)

# ----- Chemins sons
SON_TIR = "sons/tir.mp3"
SON_EXPLOSION = "sons/explosion.mp3"
SON_BOUCLIER = "sons/boubli.mp3"
SON_COLLISION = "sons/collision.mp3"
SON_MENU = "sons/jeu.mp3"
SON_CARBURANT = "sons/jeu.mp3"
SON_LASER = "sons/laser.mp3"
SON_MUSIQUE = "sons/jeu.mp3"

# ----- Chemins images
IMG_VAISSEAU_PATH = "images/vaisseau.png"
IMG_ASTEROIDE_PATH = "images/asteroide.png"
IMG_FLAMME_PATH = "images/Flamme.png"
IMG_CARBURANT_PATH = "images/carburant.png"
IMG_CADEAU_PATH = "images/bonus.png"
IMG_MENU_PATH = "images/menu.png"


# ---------------
# Sous-programmes
# ---------------

# OUTILS : AUDIO / IMAGES


def init_audio():
    # Initialise le mixer audio UNE seule fois
    if pygame.mixer.get_init() is None:
        pygame.mixer.init()


def _silence(n: int) -> pygame.mixer.Sound:
   # Crée un son muet (utile si un fichier son est absent). Cela évite les crashs et permet au jeu de tourner quand même.
    return pygame.mixer.Sound(buffer=bytes([128] * n))


def charger_sons():
    # Charge les sons du jeu.
    # Si un son est manquant ou si l'audio n'est pas disponible, on met un son muet.
  
    sons = {}

    chemins = {
        'tir': SON_TIR,
        'explosion': SON_EXPLOSION,
        'bouclier': SON_BOUCLIER,
        'collision': SON_COLLISION,
        'menu': SON_MENU,
        'carburant': SON_CARBURANT,
        'laser': SON_LASER
    }

    init_audio()
    mixer_ok = pygame.mixer.get_init() is not None

    for nom, chemin in chemins.items():
        if mixer_ok and os.path.isfile(chemin):
            sons[nom] = pygame.mixer.Sound(chemin)
        else:
            sons[nom] = _silence(8000)

    return sons


def charger_images():
     # Charge les images et les redimensionne selon les tailles définies.
    
    return {
        'vaisseau': pygame.transform.scale(
            pygame.image.load(IMG_VAISSEAU_PATH).convert_alpha(),
            (TAILLE_VAISSEAU, TAILLE_VAISSEAU) ),
        'asteroide': pygame.transform.scale(
            pygame.image.load(IMG_ASTEROIDE_PATH).convert_alpha(),
            (TAILLE_ASTEROIDE, TAILLE_ASTEROIDE) ),
        'flamme': pygame.transform.scale(
            pygame.image.load(IMG_FLAMME_PATH).convert_alpha(),
            (TAILLE_FLAMME, TAILLE_FLAMME)),
        'carburant': pygame.transform.scale(
            pygame.image.load(IMG_CARBURANT_PATH).convert_alpha(),
            (45, 60)),
        'cadeau': pygame.transform.scale(
            pygame.image.load(IMG_CADEAU_PATH).convert_alpha(),
            (45, 45) )
    ,
        # image du menu (logo)
        'menu': pygame.image.load(IMG_MENU_PATH).convert_alpha()
    }


def charger_ressources():
    # Charge les ressources du jeu : polices , musique , sons , images
    init_audio()

    font_menu = pygame.font.SysFont(None, 36)
    font_titre = pygame.font.SysFont("impact", 72)
    font_hud = pygame.font.SysFont(None, 28)
    font_big = pygame.font.SysFont("impact", 60)

    # Musique de fond
    if pygame.mixer.get_init() is not None and os.path.isfile(SON_MUSIQUE):
        pygame.mixer.music.load(SON_MUSIQUE)
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(-1)  # boucle infinie
    else:
        print("Musique de fond manquante")

    return {
        'couleurs': {},  # (réservé si besoin)
        'fonts': {'menu': font_menu, 'titre': font_titre, 'hud': font_hud, 'big': font_big},
        'sons': charger_sons(),
        'images': charger_images()
    }


def jouer_son(ressources, session, nom: str, volume_mul: float = 1.0):
     # Joue un son si le son est activé et so l'audio est disponible
    
    if not session['son_actif']:
        return
    if pygame.mixer.get_init() is None:
        return

    son = ressources['sons'].get(nom)
    if son is None:
        return

    son.set_volume(session['volume'] * volume_mul)
    son.play()



# DONNÉES : SESSION / ETAT JEU

def creer_session():
    # La session stocke des infos "joueur / options".
    # (Nom du joueur, son activé, volume, état du champ de saisie)
    
    return {'nom_joueur': '', 'son_actif': True, 'volume': 0.5, 'saisie_active': False}


def creer_fond_spatial():
    """
    Crée des objets de décor :
    - étoiles : petites particules en mouvement
    - planètes : cercles plus gros qui se déplacent lentement
    - nébuleuses : halos translucides
    """
    etoiles = []
    for _ in range(200):
        x = random.randint(0, LARGEUR)
        y = random.randint(0, HAUTEUR)
        vitesse = random.uniform(0.1, 0.8)
        taille = random.randint(1, 3)
        brillance = random.randint(150, 255)
        scintillement = random.uniform(0, 2 * math.pi)
        if random.random() < 0.2:
            couleur = random.choice([BLEU_CIEL, CYAN, JAUNE, ROSE])
        else:
            couleur = (brillance, brillance, brillance)
        etoiles.append([x, y, vitesse, taille, couleur, scintillement])

    planetes = []
    for _ in range(3):
        x = random.randint(0, LARGEUR)
        y = random.randint(0, HAUTEUR)
        rayon = random.randint(20, 60)
        couleur = random.choice([
            (100, 60, 120), (60, 100, 180), (180, 100, 60),
            (120, 180, 100), (180, 120, 180)
        ])
        vitesse = random.uniform(0.05, 0.15)
        planetes.append([x, y, rayon, couleur, vitesse])

    nebulae = []
    for _ in range(4):
        x = random.randint(0, LARGEUR)
        y = random.randint(0, HAUTEUR)
        rayon = random.randint(80, 150)
        couleur = random.choice([
            (30, 10, 50, 30), (10, 20, 40, 40), (40, 10, 30, 35), (20, 40, 60, 25)
        ])
        nebulae.append([x, y, rayon, couleur])

    return {'etoiles': etoiles, 'planetes': planetes, 'nebulae': nebulae}


def creer_etat_jeu():
    # L'état du jeu contient toutes les variables qui changent pendant la partie
    # On regroupe tout dans un dictionnaire car cela est plus clair et facile à reset
  
    etat_jeu = {
        'running': True,
        'paused': False,
        'game_over': False,
        'menu_replay_active': False,

        'score': 0,
        'score_final': 0,

        # Vies + position vaisseau
        'vies': 3,
        'vx': 150,
        'vy': HAUTEUR // 2,

        # Bouclier
        'bouclier_actif': False,
        'bouclier_debut': 0,
        'bouclier_pulse': 0.0,

        # Tunnel : liste de hauteurs (y du bord supérieur)
        'couleur_tunnel': [120, 180, 255, 180],
        'tunnel': [(HAUTEUR - LARGEUR_TUNNEL) // 2] * (LARGEUR // SEGMENT),

        # Objets et projectiles
        'asteroides': [],
        'flammes': [],
        'tirs': [],

        # Bonus
        'bonus_carburant': [],
        'cadeaux': [],

        # Ressources "énergie"
        'carburant': CARBURANT_MAX,
        'laser_charge': 100.0,

        # Laser projectiles
        'laser_tirs': [],
        'laser_last_shot': 0,

        # Accélération / décélération
        'acceleration_active': False,
        'deceleration_active': False,
        'vitesse_tunnel': VITESSE_NORMALE,
        'consommation_carburant': CONSOMMATION_NORMALE,

        # Effets visuels
        'reacteur_intensite': 0.5,

        # Débris (particules après destruction d'un astéroïde)
        'debris': [],
    }
    return etat_jeu


def reinitialiser_jeu(etat_jeu):
   # Remet l'état du jeu à zéro (rejouer).
    etat_jeu.clear()
    etat_jeu.update(creer_etat_jeu())



# DESSINS : DÉCOR / HUD


def dessiner_fond_spatial(ecran, fond):
    # Dessine un fond "espace" animé :
    # dégradé vertical , nébuleuses , planètes , étoiles qui scintillent et avancent
   
    # Dégradé
    for y in range(HAUTEUR):
        ratio = y / HAUTEUR
        r = int(5 + ratio * 10)
        g = int(5 + ratio * 15)
        b = int(20 + ratio * 25)
        pygame.draw.line(ecran, (r, g, b), (0, y), (LARGEUR, y))

    # Nébuleuses (surfaces translucides)
    for nebul in fond['nebulae']:
        neb_surface = pygame.Surface((nebul[2] * 2, nebul[2] * 2), pygame.SRCALPHA)
        pygame.draw.circle(neb_surface, nebul[3], (nebul[2], nebul[2]), nebul[2])
        ecran.blit(neb_surface, (nebul[0] - nebul[2], nebul[1] - nebul[2]))

    # Planètes
    for planete in fond['planetes']:
        x, y, rayon, couleur, vitesse = planete
        pygame.draw.circle(ecran, couleur, (int(x), int(y)), rayon)

        # Petits cratères
        for _ in range(5):
            cratere_x = x + random.randint(-rayon // 2, rayon // 2)
            cratere_y = y + random.randint(-rayon // 2, rayon // 2)
            cratere_rayon = random.randint(2, max(2, rayon // 4))
            couleur_cratere = tuple((max(0, c - 20) for c in couleur))
            pygame.draw.circle(ecran, couleur_cratere, (int(cratere_x), int(cratere_y)), cratere_rayon)

        # Anneau parfois
        if random.random() < 0.3:
            pygame.draw.ellipse(ecran, (200, 200, 220, 100),
                                (x - rayon * 1.5, y - rayon // 3, rayon * 3, rayon // 2), 2)

        # Déplacement (vers la gauche)
        planete[0] -= vitesse
        if planete[0] < -rayon * 2:
            planete[0] = LARGEUR + rayon * 2
            planete[1] = random.randint(rayon, HAUTEUR - rayon)

    # Étoiles
    temps = pygame.time.get_ticks() / 1000.0
    for etoile in fond['etoiles']:
        x, y, vitesse, taille, couleur, scintillement = etoile

        # Scintillement basé sur sin()
        scintil = math.sin(temps * (3 if taille <= 2 else 5) + scintillement) \
                  * (0.2 if taille <= 2 else 0.3) + (0.8 if taille <= 2 else 0.7)

        if isinstance(couleur, tuple) and len(couleur) == 3:
            r = int(couleur[0] * scintil)
            g = int(couleur[1] * scintil)
            b = int(couleur[2] * scintil)
            couleur_scintil = (r, g, b)
        else:
            # sécurité si "couleur" était un nombre
            brillance = int(couleur * scintil)
            couleur_scintil = (brillance, brillance, brillance)

        pygame.draw.circle(ecran, couleur_scintil, (int(x), int(y)), taille)

        # Halo pour grandes étoiles
        if taille > 2:
            halo_surface = pygame.Surface((taille * 4, taille * 4), pygame.SRCALPHA)
            pygame.draw.circle(halo_surface, (*couleur_scintil[:3], 50),
                               (taille * 2, taille * 2), taille * 2)
            ecran.blit(halo_surface, (int(x) - taille * 2, int(y) - taille * 2))

        # Petite traînée pour étoiles rapides
        if vitesse > 0.4:
            pygame.draw.line(ecran, (*couleur_scintil[:3], 100),
                             (int(x), int(y)), (int(x + vitesse * 15), int(y)), 1)

        # Déplacement
        etoile[0] -= vitesse
        if etoile[0] < -10:
            etoile[0] = LARGEUR + 10
            etoile[1] = random.randint(0, HAUTEUR)
            etoile[2] = random.uniform(0.1, 0.8)
            if random.random() < 0.2:
                etoile[4] = random.choice([BLEU_CIEL, CYAN, JAUNE, ROSE])
            else:
                etoile[4] = random.randint(150, 255)


def dessiner_coeur(ecran, x, y, taille=30, plein=True):
    # Dessine un coeur (vie) en haut à droite
    couleur = ROUGE if plein else (100, 100, 100)
    points = [
        (x, y + taille // 4),
        (x - taille // 2, y - taille // 4),
        (x - taille // 4, y - taille // 2),
        (x, y - taille // 4),
        (x + taille // 4, y - taille // 2),
        (x + taille // 2, y - taille // 4),
        (x, y + taille // 4)
    ]
    pygame.draw.polygon(ecran, couleur, points, 0 if plein else 2)
    pygame.draw.circle(ecran, couleur, (x - taille // 4, y - taille // 4), taille // 4, 0 if plein else 2)
    pygame.draw.circle(ecran, couleur, (x + taille // 4, y - taille // 4), taille // 4, 0 if plein else 2)


def dessiner_jauge(ecran, font, x, y, largeur, hauteur, valeur, valeur_max, texte, couleur_ok, couleur_mid, couleur_bad):
    # Fonction générique pour dessiner une jauge + texte
    # On choisit la couleur selon le niveau
 
    pygame.draw.rect(ecran, (50, 50, 50), (x, y, largeur, hauteur), border_radius=3)
    remplissage = (valeur / valeur_max) * largeur

    if valeur > valeur_max * 0.5:
        couleur = couleur_ok
    elif valeur > valeur_max * 0.2:
        couleur = couleur_mid
    else:
        couleur = couleur_bad

    pygame.draw.rect(ecran, couleur, (x, y, remplissage, hauteur), border_radius=3)
    pygame.draw.rect(ecran, BLANC, (x, y, largeur, hauteur), 2, border_radius=3)

    texte_surface = font.render(f"{texte}: {int(valeur)}%", True, BLANC)
    ecran.blit(texte_surface, (x + largeur + 10, y - 5))


def dessiner_hud(ecran, etat_jeu, ressources, session):
    # Affiche score, son, joueur, vies, jauges, instructions
    font = ressources['fonts']['hud']

    # Score + infos
    ecran.blit(font.render(f"Score : {etat_jeu['score']}", True, BLANC), (10, 10))
    etat_son = 'ON' if session['son_actif'] else 'OFF'
    ecran.blit(font.render(f"Son : {etat_son} (M)", True, BLANC), (10, 35))
    ecran.blit(font.render(f"Joueur : {session['nom_joueur']}", True, BLANC), (10, 60))

    # Vies en coeurs (haut droite)
    marge_droite = 20
    espacement = 40
    y_coeurs = 30
    for i in range(etat_jeu['vies']):
        x = LARGEUR - marge_droite - i * espacement
        dessiner_coeur(ecran, x, y_coeurs, 30, True)

    # Jauges : carburant + laser
    dessiner_jauge(
        ecran, font, 10, 100, 200, 20,
        etat_jeu['carburant'], CARBURANT_MAX,
        "Carburant", VERT, JAUNE, ROUGE )
    dessiner_jauge(
        ecran, font, 10, 130, 200, 20,
        etat_jeu['laser_charge'], 100.0,
        "Laser", ROSE, VIOLET, (200, 100, 200) )

    # Indication laser si utilisable
    if etat_jeu['laser_charge'] >= LASER_SEUIL_ACTIVATION:
        instruction_laser = font.render("Appuyez sur L pour tirer (laser)", True, CYAN)
        ecran.blit(instruction_laser, (LARGEUR - 330, 100))

    # Indications accélération / décélération
    if etat_jeu['acceleration_active']:
        if pygame.time.get_ticks() % 500 < 250:
            texte_accel = font.render("ACCÉLÉRATION ACTIVE !", True, ORANGE)
            ecran.blit(texte_accel, (LARGEUR // 2 - texte_accel.get_width() // 2, 10))

    if etat_jeu['deceleration_active']:
        if pygame.time.get_ticks() % 500 < 250:
            texte_decel = font.render("DÉCÉLÉRATION ACTIVE", True, CYAN)
            ecran.blit(texte_decel, (LARGEUR // 2 - texte_decel.get_width() // 2, 40))

    # Rappels touches
    ecran.blit(font.render("A : accélérer", True, VERT), (LARGEUR - 330, 130))
    ecran.blit(font.render("D : ralentir", True, ROSE), (LARGEUR - 330, 160))


def afficher_pause(ecran, ressources):
    # Affiche un écran 'PAUSE' au centre
    font_big = ressources['fonts']['big']
    texte = font_big.render("PAUSE", True, JAUNE)
    ecran.blit(texte, (LARGEUR // 2 - texte.get_width() // 2, HAUTEUR // 2 - texte.get_height() // 2))


def afficher_game_over(ecran, ressources, etat_jeu):
    # Affiche un écran Game Over + score final
    font_big = ressources['fonts']['big']
    font = ressources['fonts']['menu']

    overlay = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    ecran.blit(overlay, (0, 0))

    texte = font_big.render("GAME OVER", True, ROUGE)
    ecran.blit(texte, (LARGEUR // 2 - texte.get_width() // 2, 140))

    score = font.render(f"Score final : {etat_jeu['score_final']}", True, BLANC)
    ecran.blit(score, (LARGEUR // 2 - score.get_width() // 2, 220))



# MÉCANIQUES : TUNNEL


def dessiner_tunnel(ecran, etat_jeu):
    # Met à jour ET dessine le tunnel
    # Le tunnel est une liste 'tunnel' où chaque valeur est le y du plafond
    
    tunnel = etat_jeu['tunnel']
    couleur = etat_jeu['couleur_tunnel']

    if (not etat_jeu['paused']) and (not etat_jeu['menu_replay_active']):
        # nouveau segment : on part du dernier et on ajoute une variation
        nouveau = tunnel[-1] + random.randint(-TUNNEL_MAX_DELTA, TUNNEL_MAX_DELTA)

        # on limite le nouveau y pour éviter que le tunnel sorte de l'écran
        nouveau = max(TUNNEL_MIN_Y, min(HAUTEUR - LARGEUR_TUNNEL - TUNNEL_MIN_Y, nouveau))

        tunnel.append(nouveau)
        tunnel.pop(0)

    # dessin segment par segment
    x = 0
    for y in tunnel:
        tunnel_surf = pygame.Surface((SEGMENT, HAUTEUR), pygame.SRCALPHA)

        # "murs" du tunnel : haut et bas
        pygame.draw.rect(tunnel_surf, (*couleur[:3], 100), (0, 0, SEGMENT, y))
        pygame.draw.rect(tunnel_surf, (*couleur[:3], 100), (0, y + LARGEUR_TUNNEL, SEGMENT, HAUTEUR - y - LARGEUR_TUNNEL))

        # contours
        pygame.draw.rect(tunnel_surf, (200, 230, 255, 150), (0, 0, SEGMENT, y), 2)
        pygame.draw.rect(tunnel_surf, (200, 230, 255, 150),
                         (0, y + LARGEUR_TUNNEL, SEGMENT, HAUTEUR - y - LARGEUR_TUNNEL), 2)

        ecran.blit(tunnel_surf, (x, 0))
        x += SEGMENT

# FONCTIONS COLLISION

def collision_rect(ax, ay, aw, ah, bx, by, bw, bh):
    # Collision rectangle-rectangle 
    return (ax < bx + bw and
            ax + aw > bx and
            ay < by + bh and
            ay + ah > by)

def point_in_rect(px, py, rx, ry, rw, rh):
    # Vrai si le point (px, py) est dans le rectangle (rx,ry,rw,rh)
    return (rx <= px <= rx + rw) and (ry <= py <= ry + rh)
# MÉCANIQUES : OBSTACLES / BONUS


def dessiner_obstacles(etat_jeu):
    # Ajoute parfois des obstacles / bonus à des positions aléatoires du tunnel.
    # On choisit un index 'i' dans la liste tunnel, puis on place l'objet dans le couloir.

    if etat_jeu['paused'] or etat_jeu['menu_replay_active']:
        return

    tunnel = etat_jeu['tunnel']

    if random.randint(0, 100) < PROBA_ASTEROIDE_SUR_100:
        i = random.randint(0, len(tunnel) - 1)
        etat_jeu['asteroides'].append([i * SEGMENT, tunnel[i] + random.randint(30, LARGEUR_TUNNEL - 30)])

    if random.randint(0, 200) < PROBA_FLAMME_SUR_200:
        i = random.randint(0, len(tunnel) - 1)
        etat_jeu['flammes'].append([i * SEGMENT, tunnel[i] + random.randint(30, LARGEUR_TUNNEL - 30)])

    if random.randint(0, 300) < PROBA_CARB_SUR_300:
        i = random.randint(0, len(tunnel) - 1)
        etat_jeu['bonus_carburant'].append([i * SEGMENT, tunnel[i] + random.randint(30, LARGEUR_TUNNEL - 30)])

    if random.randint(0, 600) < PROBA_CADEAU_SUR_600:
        i = random.randint(0, len(tunnel) - 1)
        etat_jeu['cadeaux'].append([i * SEGMENT, tunnel[i] + random.randint(30, LARGEUR_TUNNEL - 30)])


def update_obstacles(ecran, etat_jeu, ressources):
    # Déplace et dessine obstacles / bonus.
    # Le tunnel avance vers la gauche : donc les obstacles x diminuent.

    images = ressources['images']

    if (not etat_jeu['paused']) and (not etat_jeu['menu_replay_active']):
        # Déplacement en fonction de la vitesse actuelle du tunnel
        for a in etat_jeu['asteroides']:
            a[0] -= etat_jeu['vitesse_tunnel']
        for f in etat_jeu['flammes']:
            f[0] -= etat_jeu['vitesse_tunnel']
        for b in etat_jeu['bonus_carburant']:
            b[0] -= etat_jeu['vitesse_tunnel']
        for c in etat_jeu['cadeaux']:
            c[0] -= etat_jeu['vitesse_tunnel']

        # Nettoyage : on supprime ceux qui sortent de l'écran
        etat_jeu['cadeaux'] = [c for c in etat_jeu['cadeaux'] if c[0] > -50]
        etat_jeu['asteroides'] = [a for a in etat_jeu['asteroides'] if a[0] > -TAILLE_ASTEROIDE]
        etat_jeu['flammes'] = [f for f in etat_jeu['flammes'] if f[0] > -TAILLE_FLAMME]
        etat_jeu['bonus_carburant'] = [b for b in etat_jeu['bonus_carburant'] if b[0] > -20]

        # Carburant diminue tant qu'il en reste
        if etat_jeu['carburant'] > 0:
            etat_jeu['carburant'] -= etat_jeu['consommation_carburant']
            if etat_jeu['carburant'] < 0:
                etat_jeu['carburant'] = 0

    # Dessin des objets
    for a in etat_jeu['asteroides']:
        ecran.blit(images['asteroide'], a)
    for f in etat_jeu['flammes']:
        ecran.blit(images['flamme'], f)
    for b in etat_jeu['bonus_carburant']:
        ecran.blit(images['carburant'], b)
    for c in etat_jeu['cadeaux']:
        ecran.blit(images['cadeau'], c)

# MÉCANIQUES : LASER / TIRS

def tirer_laser(etat_jeu, ressources, session):
    # Ajoute un projectile laser si : 
    # cooldown OK , charge suffisante , pas en pause / menu replay
  
    maintenant = pygame.time.get_ticks()

    if maintenant - etat_jeu.get('laser_last_shot', 0) < LASER_COOLDOWN_MS:
        return
    if etat_jeu['laser_charge'] < LASER_SEUIL_ACTIVATION:
        return
    if etat_jeu['paused'] or etat_jeu['menu_replay_active']:
        return

    # Position du tir : devant le vaisseau
    x = etat_jeu['vx'] + TAILLE_VAISSEAU
    y = etat_jeu['vy'] + TAILLE_VAISSEAU // 2

    etat_jeu['laser_tirs'].append([x, y])
    etat_jeu['laser_last_shot'] = maintenant

    # Consommation d'énergie
    etat_jeu['laser_charge'] = max(0.0, etat_jeu['laser_charge'] - LASER_COUT_TIR)

    jouer_son(ressources, session, 'laser', 0.8)


def recharger_laser(etat_jeu):
    # Recharge le laser progressivement (si pas en pause / replay)
    if etat_jeu['paused'] or etat_jeu['menu_replay_active']:
        return
    etat_jeu['laser_charge'] += LASER_RECHARGE
    if etat_jeu['laser_charge'] > 100:
        etat_jeu['laser_charge'] = 100


def dessiner_laser(ecran, etat_jeu, ressources, session):
    # Met à jour + dessine les tirs laser
    # Détruit les astéroïdes touchés, crée des débris, augmente le score

    tirs = etat_jeu.get('laser_tirs', [])
    asteroide_touche = False

    # Déplacement des tirs (sauf en pause)
    if not etat_jeu['paused']:
        tirs = [[x + LASER_TIR_VITESSE, y] for (x, y) in tirs]

    # Supprimer les tirs hors écran
    tirs = [t for t in tirs if t[0] < LARGEUR + 20]

    # Dessin des tirs (une seule fois)
    for x, y in tirs:
        pygame.draw.circle(ecran, (255, 220, 80), (int(x), int(y)), LASER_TIR_RAYON + 4)
        pygame.draw.circle(ecran, (255, 255, 160), (int(x), int(y)), LASER_TIR_RAYON)

    # Collisions tirs / astéroïdes
    asteroides_restants = []
    tirs_restants = tirs

    for a in etat_jeu['asteroides']:
        a_rect = pygame.Rect(a[0], a[1], TAILLE_ASTEROIDE, TAILLE_ASTEROIDE)
        touche = False

        for t in tirs:
            t_rect = pygame.Rect(
                int(t[0]) - LASER_TIR_RAYON, int(t[1]) - LASER_TIR_RAYON,
                LASER_TIR_RAYON * 2, LASER_TIR_RAYON * 2
            )
            if collision_rect(
                int(t[0]) - LASER_TIR_RAYON, int(t[1]) - LASER_TIR_RAYON,
                LASER_TIR_RAYON * 2, LASER_TIR_RAYON * 2,
                a[0], a[1], TAILLE_ASTEROIDE, TAILLE_ASTEROIDE
            ):
                touche = True
                asteroide_touche = True

                # Centre de l'astéroïde pour faire apparaître les miettes
                cx = a[0] + TAILLE_ASTEROIDE // 2
                cy = a[1] + TAILLE_ASTEROIDE // 2
                creer_debris_asteroide(etat_jeu, cx, cy, nb=20)
                break

        if not touche:
            asteroides_restants.append(a)
        else:
            etat_jeu['score'] += 10

    etat_jeu['laser_tirs'] = tirs_restants
    etat_jeu['asteroides'] = asteroides_restants

    if asteroide_touche:
        jouer_son(ressources, session, 'explosion', 0.5)


def creer_debris_asteroide(etat_jeu, x, y, nb=18):
    # Crée des miettes (particules) à la position (x, y)
    for _ in range(nb):
        vx = random.uniform(-2.5, 2.5)
        vy = random.uniform(-2.5, 2.5)
        vie = random.randint(350, 700)   # durée de vie en ms
        rayon = random.randint(2, 4)
        etat_jeu['debris'].append([x, y, vx, vy, vie, rayon])


def dessiner_debris(ecran, etat_jeu):
    # Met à jour + dessine les débris. Disparaissent quand leur vie tombe à 0
    # En pause : on dessine sans bouger
    if etat_jeu['paused']:
        for x, y, vx, vy, vie, rayon in etat_jeu['debris']:
            pygame.draw.circle(ecran, (200, 200, 200), (int(x), int(y)), rayon)
        return

    # Approx ms/frame 
    dt = 1000 / FPS_JEU
    nouveaux = []

    for x, y, vx, vy, vie, rayon in etat_jeu['debris']:
        vie -= dt

        # Déplacement + entraînement vers la gauche (comme le tunnel)
        x += vx - etat_jeu['vitesse_tunnel'] * 0.6
        y += vy
        vy += 0.06  # petite gravité

        pygame.draw.circle(ecran, (200, 200, 200), (int(x), int(y)), rayon)

        if vie > 0 and x > -30 and y > -30 and y < HAUTEUR + 30:
            nouveaux.append([x, y, vx, vy, vie, rayon])

    etat_jeu['debris'] = nouveaux



# MÉCANIQUES : VITESSE / ACCEL

def vaisseau_acceleration(etat_jeu):
    # Ajuste la vitesse du tunnel + consommation en fonction des touches A/D.
    # Priorité : accélération > décélération > normal.

    if etat_jeu['paused'] or etat_jeu['menu_replay_active']:
        return

    if etat_jeu['acceleration_active'] and etat_jeu['carburant'] > 0:
        etat_jeu['vitesse_tunnel'] = VITESSE_ACCELEREE
        etat_jeu['consommation_carburant'] = CONSOMMATION_ACCELEREE

    elif etat_jeu['deceleration_active']:
        etat_jeu['vitesse_tunnel'] = VITESSE_RALENTIE
        etat_jeu['consommation_carburant'] = CONSOMMATION_RALENTIE

    else:
        etat_jeu['vitesse_tunnel'] = VITESSE_NORMALE
        etat_jeu['consommation_carburant'] = CONSOMMATION_NORMALE


def dessiner_effet_acceleration(ecran, etat_jeu):
    """Effets visuels simples quand l'accélération est active."""
    if etat_jeu['acceleration_active'] and etat_jeu['carburant'] > 0:
        for _ in range(3):
            particule_x = etat_jeu['vx'] - random.randint(5, 15)
            particule_y = etat_jeu['vy'] + random.randint(0, TAILLE_VAISSEAU)
            particule_rayon = random.randint(2, 4)
            particule_couleur = random.choice([ORANGE, JAUNE, ROUGE])
            pygame.draw.circle(ecran, particule_couleur, (particule_x, particule_y), particule_rayon)


# MÉCANIQUES : VAISSEAU / BOUCLIER


def deplacement_vaisseau(etat_jeu):
    # Déplacement vertical du vaisseau (flèches haut/bas)
    if etat_jeu['paused'] or etat_jeu['menu_replay_active']:
        return

    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP]:
        etat_jeu['vy'] -= VITESSE_VAISSEAU
    if keys[pygame.K_DOWN]:
        etat_jeu['vy'] += VITESSE_VAISSEAU

    # Empêcher de sortir de l'écran
    etat_jeu['vy'] = max(0, min(HAUTEUR - TAILLE_VAISSEAU, etat_jeu['vy']))


def vaisseau_bouclier(etat_jeu):
    # Désactive le bouclier quand sa durée est dépassée
    if etat_jeu['bouclier_actif']:
        if pygame.time.get_ticks() - etat_jeu['bouclier_debut'] > DUREE_BOUCLIER:
            etat_jeu['bouclier_actif'] = False


def dessiner_bouclier(ecran, etat_jeu):
    # Dessine un bouclier pulsant autour du vaisseau
    if etat_jeu['bouclier_actif']:
        etat_jeu['bouclier_pulse'] += 0.1
        size = TAILLE_BOUCLIER + int(5 * math.sin(etat_jeu['bouclier_pulse']))
        shield = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(shield, (100, 200, 255, 160), (size // 2, size // 2), size // 2, 3)
        ecran.blit(shield, (etat_jeu['vx'] - size // 2 + 30, etat_jeu['vy'] - size // 2 + 30))


def dessiner_vaisseau(ecran, etat_jeu, ressources):
    # Dessine le vaisseau avec un effet de réacteur.
    # Renvoie le rectangle du vaisseau (utile pour collisions).
 
    img_vaisseau = ressources['images']['vaisseau']
    vx, vy = etat_jeu['vx'], etat_jeu['vy']

    # Réacteurs (effet visuel)
    intensite = etat_jeu['reacteur_intensite']
    if intensite > 0.1:
        reacteur_x = vx - 20
        reacteur_y = vy + TAILLE_VAISSEAU // 2

        couleur_base = (255, 200, 100, int(200 * intensite))
        couleur_centre = (255, 255, 200, int(150 * intensite))

        taille_reacteur = int(15 * intensite)
        taille_centre = int(8 * intensite)

        pygame.draw.circle(ecran, couleur_base, (int(reacteur_x), int(reacteur_y - 10)), taille_reacteur)
        pygame.draw.circle(ecran, couleur_centre, (int(reacteur_x), int(reacteur_y - 10)), taille_centre)
        pygame.draw.circle(ecran, couleur_base, (int(reacteur_x), int(reacteur_y + 10)), taille_reacteur)
        pygame.draw.circle(ecran, couleur_centre, (int(reacteur_x), int(reacteur_y + 10)), taille_centre)

        if etat_jeu['acceleration_active']:
            longueur_flamme = int(25 * intensite)
            points_gauche = [
                (reacteur_x, reacteur_y - 10),
                (reacteur_x - longueur_flamme, reacteur_y - 5),
                (reacteur_x - longueur_flamme + 5, reacteur_y - 15)
            ]
            points_droite = [
                (reacteur_x, reacteur_y + 10),
                (reacteur_x - longueur_flamme, reacteur_y + 5),
                (reacteur_x - longueur_flamme + 5, reacteur_y + 15)
            ]
            pygame.draw.polygon(ecran, (255, 100, 0), points_gauche)
            pygame.draw.polygon(ecran, (255, 100, 0), points_droite)

    # Dessin du vaisseau
    ecran.blit(img_vaisseau, (vx, vy))

    return pygame.Rect(vx, vy, TAILLE_VAISSEAU, TAILLE_VAISSEAU)


# MÉCANIQUES : COLLISIONS

def gerer_collisions(ecran, etat_jeu, ressources, session):
    # Gère les collisions :
    # tunnel , astéroïdes / flammes , bonus carburant , cadeaux (vie +1)

    if etat_jeu['paused'] or etat_jeu['menu_replay_active']:
        return

    vx, vy = etat_jeu['vx'], etat_jeu['vy']
    vw, vh = TAILLE_VAISSEAU, TAILLE_VAISSEAU
    idx = etat_jeu['vx'] // SEGMENT
    collision = False

    # Collision contre le tunnel (si pas de bouclier)
    if idx < len(etat_jeu['tunnel']):
        plafond = etat_jeu['tunnel'][idx]
        sol = plafond + LARGEUR_TUNNEL
        if (etat_jeu['vy'] < plafond or etat_jeu['vy'] + TAILLE_VAISSEAU > sol) and (not etat_jeu['bouclier_actif']):
            collision = True

    # Collision astéroïdes
    for a in etat_jeu['asteroides'][:]:
        a_rect = pygame.Rect(a[0], a[1], TAILLE_ASTEROIDE, TAILLE_ASTEROIDE)
        if collision_rect(vx, vy, vw, vh, a[0], a[1], TAILLE_ASTEROIDE, TAILLE_ASTEROIDE) and (not etat_jeu['bouclier_actif']):
            collision = True
            etat_jeu['asteroides'].remove(a)

    # Collision flammes
    for f in etat_jeu['flammes'][:]:
        f_rect = pygame.Rect(f[0], f[1], TAILLE_FLAMME, TAILLE_FLAMME)
        if collision_rect(vx, vy, vw, vh, f[0], f[1], TAILLE_FLAMME, TAILLE_FLAMME) and (not etat_jeu['bouclier_actif']):
            collision = True
            etat_jeu['flammes'].remove(f)

    # Bonus carburant
    carburant_img = ressources['images']['carburant']
    for b in etat_jeu['bonus_carburant'][:]:
        b_rect = carburant_img.get_rect(topleft=(b[0], b[1]))
        if collision_rect(vx, vy, vw, vh, b_rect.x, b_rect.y, b_rect.w, b_rect.h):
            etat_jeu['carburant'] = min(CARBURANT_MAX, etat_jeu['carburant'] + REMPLISSAGE_CARBURANT)
            etat_jeu['bonus_carburant'].remove(b)
            etat_jeu['score'] += 50
            jouer_son(ressources, session, 'carburant', 1.0)

    # Cadeaux : +1 vie
    cadeau_img = ressources['images']['cadeau']
    for c in etat_jeu['cadeaux'][:]:
        c_rect = cadeau_img.get_rect(topleft=(c[0], c[1]))
        if collision_rect(vx, vy, vw, vh, c_rect.x, c_rect.y, c_rect.w, c_rect.h):
            etat_jeu['vies'] = min(VIES_MAX, etat_jeu['vies'] + 1)
            etat_jeu['cadeaux'].remove(c)
            etat_jeu['score'] += 100

    # Si collision : perdre une vie + reset partiel
    if collision and (not etat_jeu['bouclier_actif']):
        etat_jeu['vies'] -= 1
        jouer_son(ressources, session, 'collision', 1.0)

        # Petites étincelles
        for _ in range(20):
            spark_x = random.randint(etat_jeu['vx'], etat_jeu['vx'] + TAILLE_VAISSEAU)
            spark_y = random.randint(etat_jeu['vy'], etat_jeu['vy'] + TAILLE_VAISSEAU)
            pygame.draw.circle(ecran, ORANGE, (spark_x, spark_y), 3)

        # Remettre le vaisseau au centre
        etat_jeu['vx'], etat_jeu['vy'] = (150, HAUTEUR // 2)

        # On nettoie les obstacles présents
        etat_jeu['asteroides'].clear()
        etat_jeu['flammes'].clear()
        etat_jeu['bonus_carburant'].clear()

        # Conditions de fin
        if etat_jeu['vies'] <= 0 or etat_jeu['carburant'] <= 0:
            etat_jeu['score_final'] = etat_jeu['score']
            etat_jeu['game_over'] = True
            etat_jeu['menu_replay_active'] = True

            # Effet si carburant à 0
            if etat_jeu['carburant'] <= 0:
                for _ in range(30):
                    spark_x = random.randint(etat_jeu['vx'], etat_jeu['vx'] + TAILLE_VAISSEAU)
                    spark_y = random.randint(etat_jeu['vy'], etat_jeu['vy'] + TAILLE_VAISSEAU)
                    pygame.draw.circle(ecran, (100, 100, 255), (spark_x, spark_y), 4)


# MENUS : ACCUEIL / REJOUER

def boucle_menu(ecran, horloge, ressources, fond, session):
    # Affiche le menu principal :
    # entrée du nom ,  bouton jouer 
    # Retourne (ok, nom)

    font_menu = ressources['fonts']['menu']

    # Préparation du logo 
    menu_img_original = ressources['images']['menu']

    # Réglages du logo
    y_menu = 30                 # position verticale du logo
    menu_largeur_voulue = 780   # taille souhaitée du logo

    # Taille du bloc "UI" (texte + input + bouton)
    ui_block_height = 210
    marge_bas = 30
    espace_sous_logo = 20

    # On calcule une première taille du logo
    ratio = menu_largeur_voulue / menu_img_original.get_width()
    menu_largeur = menu_largeur_voulue
    menu_hauteur = int(menu_img_original.get_height() * ratio)

    # Position de départ de l'UI si on garde cette taille
    y_ui = y_menu + menu_hauteur + espace_sous_logo

    # Si l'UI descend trop bas, on réduit le logo pour que tout rentre bien
    max_y_ui = HAUTEUR - ui_block_height - marge_bas
    if y_ui > max_y_ui:
        # Hauteur maximale autorisée pour le logo
        menu_hauteur_max = max(120, max_y_ui - y_menu - espace_sous_logo)
        ratio = menu_hauteur_max / menu_img_original.get_height()
        menu_hauteur = int(menu_img_original.get_height() * ratio)
        menu_largeur = int(menu_img_original.get_width() * ratio)
        y_ui = y_menu + menu_hauteur + espace_sous_logo

    # Redimensionnement final (lissé)
    menu_img = pygame.transform.smoothscale(menu_img_original, (menu_largeur, menu_hauteur))
    x_menu = LARGEUR // 2 - menu_largeur // 2

    # Placement de l'interface (sous le logo)
    instruction_y = y_ui
    input_y = y_ui + 40
    message_y = y_ui + 100
    bouton_y = y_ui + 135

    input_rect = pygame.Rect(LARGEUR // 2 - 200, input_y, 400, 50)
    jouer_rect = pygame.Rect(LARGEUR // 2 - 130, bouton_y, 260, 70)

    nom_joueur = ''
    session['saisie_active'] = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return (False, '')

            if event.type == pygame.MOUSEBUTTONDOWN:
                if input_rect.collidepoint(event.pos):
                    session['saisie_active'] = True
                else:
                    session['saisie_active'] = False

                if jouer_rect.collidepoint(event.pos) and nom_joueur.strip() != '':
                    jouer_son(ressources, session, 'menu', 1.0)
                    session['nom_joueur'] = nom_joueur.strip()
                    return (True, session['nom_joueur'])

            if event.type == pygame.KEYDOWN and session['saisie_active']:
                if event.key == pygame.K_RETURN:
                    if nom_joueur.strip() != '':
                        session['nom_joueur'] = nom_joueur.strip()
                        return (True, session['nom_joueur'])
                elif event.key == pygame.K_BACKSPACE:
                    nom_joueur = nom_joueur[:-1]
                elif len(nom_joueur) < 20:
                    nom_joueur += event.unicode

        # Dessin du menu
        dessiner_fond_spatial(ecran, fond)

        overlay = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        ecran.blit(overlay, (0, 0))

        # Logo (image menu.png)
        ecran.blit(menu_img, (x_menu, y_menu))

        # Texte + input + bouton
        instruction = font_menu.render("Entrez votre nom :", True, BLANC)
        ecran.blit(instruction, (LARGEUR // 2 - instruction.get_width() // 2, instruction_y))

        couleur_bord = BLEU_NEON if session['saisie_active'] else GRIS_INPUT
        pygame.draw.rect(ecran, couleur_bord, input_rect, 2, border_radius=10)

        text_surface = font_menu.render(nom_joueur, True, BLANC)
        ecran.blit(text_surface, (input_rect.x + 10, input_rect.y + 15))

        survol = jouer_rect.collidepoint(pygame.mouse.get_pos())
        couleur_btn = VERT if nom_joueur.strip() != '' and survol else (80, 180, 80)
        pygame.draw.rect(ecran, couleur_btn, jouer_rect, border_radius=15)
        pygame.draw.rect(ecran, BLANC, jouer_rect, 2, border_radius=15)

        texte_bouton = font_menu.render("JOUER", True, BLANC)
        ecran.blit(texte_bouton, (
            jouer_rect.x + jouer_rect.width // 2 - texte_bouton.get_width() // 2,
            jouer_rect.y + jouer_rect.height // 2 - texte_bouton.get_height() // 2
        ))

        if nom_joueur.strip() == '':
            message = font_menu.render("Veuillez entrer un nom", True, ROUGE)
            ecran.blit(message, (LARGEUR // 2 - message.get_width() // 2, message_y))

        pygame.display.flip()
        horloge.tick(FPS_MENU)


def menu_replay(ecran, etat_jeu, ressources):
    # Menu de fin : rejouer / quitter.

    if not etat_jeu['menu_replay_active']:
        return

    font_menu = ressources['fonts']['menu']
    btn_rejouer = pygame.Rect(LARGEUR // 2 - 110, 320, 220, 55)
    btn_quitter = pygame.Rect(LARGEUR // 2 - 110, 390, 220, 55)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            etat_jeu['running'] = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                etat_jeu['running'] = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()
            if btn_rejouer.collidepoint(mx, my):
                reinitialiser_jeu(etat_jeu)
            elif btn_quitter.collidepoint(mx, my):
                etat_jeu['running'] = False

    pygame.draw.rect(ecran, VERT, btn_rejouer, border_radius=15)
    pygame.draw.rect(ecran, ROSE, btn_quitter, border_radius=15)
    pygame.draw.rect(ecran, BLANC, btn_rejouer, 2, border_radius=15)
    pygame.draw.rect(ecran, BLANC, btn_quitter, 2, border_radius=15)

    t1 = font_menu.render("REJOUER", True, BLANC)
    t2 = font_menu.render("QUITTER", True, BLANC)

    ecran.blit(t1, (btn_rejouer.centerx - t1.get_width() // 2, btn_rejouer.centery - t1.get_height() // 2))
    ecran.blit(t2, (btn_quitter.centerx - t2.get_width() // 2, btn_quitter.centery - t2.get_height() // 2))


# EVENTS : CLAVIER / SOURIS


def gerer_events(etat_jeu, ressources, session):
    # Lit les événements pygame et modifie l'état du jeu en conséquence
    # (pause, quitter, tirs, bouclier, son, accélération...)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            etat_jeu['running'] = False

        elif event.type == pygame.KEYDOWN:
            # Pause
            if event.key == pygame.K_p:
                etat_jeu['paused'] = not etat_jeu['paused']

            # Quitter
            elif event.key == pygame.K_ESCAPE:
                etat_jeu['running'] = False

            # Son ON/OFF
            elif event.key == pygame.K_m:
                session['son_actif'] = not session['son_actif']
                if pygame.mixer.get_init() is not None:
                    pygame.mixer.music.set_volume(0.3 if session['son_actif'] else 0.0)

            # A : accélérer / D : ralentir
            elif event.key == pygame.K_a:
                etat_jeu['acceleration_active'] = True
                etat_jeu['deceleration_active'] = False

            elif event.key == pygame.K_d:
                etat_jeu['deceleration_active'] = True
                etat_jeu['acceleration_active'] = False

            # Actions en jeu (si pas en pause / replay)
            if (not etat_jeu['paused']) and (not etat_jeu['menu_replay_active']):
                if event.key == pygame.K_SPACE:
                    etat_jeu['tirs'].append([
                        etat_jeu['vx'] + TAILLE_VAISSEAU,
                        etat_jeu['vy'] + TAILLE_VAISSEAU // 2
                    ])
                    jouer_son(ressources, session, 'tir', 1.0)

                elif event.key == pygame.K_s and (not etat_jeu['bouclier_actif']):
                    etat_jeu['bouclier_actif'] = True
                    etat_jeu['bouclier_debut'] = pygame.time.get_ticks()
                    jouer_son(ressources, session, 'bouclier', 1.0)

                elif event.key == pygame.K_l:
                    tirer_laser(etat_jeu, ressources, session)

        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_a:
                etat_jeu['acceleration_active'] = False
            elif event.key == pygame.K_d:
                etat_jeu['deceleration_active'] = False


# BOUCLE PRINCIPALE JEU


def jeu_principal(ecran, horloge, ressources, fond, session, etat_jeu):
    """
    Boucle principale.
    Deux modes :
    - mode "menu replay" (quand game over)
    - mode normal
    """
    while etat_jeu['running']:

        # Mode fin Replay : rejouer/quitter
        if etat_jeu['menu_replay_active']:
            dessiner_fond_spatial(ecran, fond)
            dessiner_tunnel(ecran, etat_jeu)
            update_obstacles(ecran, etat_jeu, ressources)
            dessiner_laser(ecran, etat_jeu, ressources, session)
            dessiner_debris(ecran, etat_jeu)
            dessiner_vaisseau(ecran, etat_jeu, ressources)
            dessiner_bouclier(ecran, etat_jeu)
            dessiner_hud(ecran, etat_jeu, ressources, session)

            if etat_jeu['game_over']:
                afficher_game_over(ecran, ressources, etat_jeu)

            menu_replay(ecran, etat_jeu, ressources)

            pygame.display.flip()
            horloge.tick(FPS_JEU)

        # Mode jeu normal
        else:
            gerer_events(etat_jeu, ressources, session)

            if not etat_jeu['running']:
                break

            horloge.tick(FPS_JEU)

            # Score qui augmente (si pas en pause)
            if not etat_jeu['paused']:
                etat_jeu['score'] += 1

            # Mises à jour logique
            deplacement_vaisseau(etat_jeu)
            vaisseau_acceleration(etat_jeu)
            vaisseau_bouclier(etat_jeu)
            recharger_laser(etat_jeu)
            dessiner_obstacles(etat_jeu)

            # Dessins
            dessiner_fond_spatial(ecran, fond)
            dessiner_tunnel(ecran, etat_jeu)
            update_obstacles(ecran, etat_jeu, ressources)
            dessiner_laser(ecran, etat_jeu, ressources, session)
            dessiner_debris(ecran, etat_jeu)
            dessiner_vaisseau(ecran, etat_jeu, ressources)
            dessiner_effet_acceleration(ecran, etat_jeu)
            dessiner_bouclier(ecran, etat_jeu)
            gerer_collisions(ecran, etat_jeu, ressources, session)
            dessiner_hud(ecran, etat_jeu, ressources, session)

            # Pause
            if etat_jeu['paused']:
                afficher_pause(ecran, ressources)

            # Game over : bascule vers Menu Replay
            if etat_jeu['game_over']:
                etat_jeu['score_final'] = etat_jeu['score']
                etat_jeu['menu_replay_active'] = True
                afficher_game_over(ecran, ressources, etat_jeu)
                menu_replay(ecran, etat_jeu, ressources)

            pygame.display.flip()


# -------------------
# Programme principal
# -------------------

def main():
    pygame.init()   # Point d'entrée du jeu

    ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
    pygame.display.set_caption("Space DH (pédago)")

    horloge = pygame.time.Clock()

    ressources = charger_ressources()
    session = creer_session()
    fond = creer_fond_spatial()

    ok, nom = boucle_menu(ecran, horloge, ressources, fond, session)
    if not ok:
        pygame.quit()
        return

    session['nom_joueur'] = nom if nom else "Joueur"
    etat_jeu = creer_etat_jeu()

    jeu_principal(ecran, horloge, ressources, fond, session, etat_jeu)

    pygame.quit()



main()
