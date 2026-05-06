from flask import Blueprint, render_template, current_app
from datetime import date

alertes_bp = Blueprint('alertes', __name__, url_prefix='/alertes')

from flask_mysqldb import MySQL

def get_db():
    from app import mysql
    return mysql

# ══════════════════════════════════════════════════════
# RÈGLES MÉTIER
# Prend un relevé météo, retourne une liste d'alertes
# à créer (type, niveau) ou liste vide si rien
# ══════════════════════════════════════════════════════
def analyser_meteo(meteo):
    alertes = []

    humidite    = meteo['humidite']
    temperature = meteo['temperature']
    pluie_mm    = meteo['pluie_mm']

    # Règle 1 : humidité très élevée → risque maladie élevé
    if humidite > 85:
        alertes.append({
            'type'   : 'Risque maladie',
            'niveau' : 3,
            'message': f"Humidité très élevée ({humidite}%) : risque de maladie fongique élevé"
        })

    # Règle 2 : humidité élevée → risque maladie moyen
    elif humidite > 70:
        alertes.append({
            'type'   : 'Risque maladie',
            'niveau' : 2,
            'message': f"Humidité élevée ({humidite}%) : surveiller l'apparition de maladies"
        })

    # Règle 3 : chaleur + aucune pluie → stress hydrique moyen
    if pluie_mm == 0 and temperature > 25:
        alertes.append({
            'type'   : 'Stress hydrique',
            'niveau' : 2,
            'message': f"Aucune pluie et température élevée ({temperature}°C) : risque de stress hydrique"
        })

    # Règle 4 : grosse chaleur + très peu de pluie → stress hydrique élevé
    if pluie_mm < 5 and temperature > 28:
        alertes.append({
            'type'   : 'Stress hydrique',
            'niveau' : 3,
            'message': f"Température critique ({temperature}°C) et pluie insuffisante ({pluie_mm}mm) : stress hydrique sévère"
        })

    return alertes


# ══════════════════════════════════════════════════════
# GÉNÉRATION AUTOMATIQUE DES ALERTES
# À appeler manuellement via /alertes/generer
# ══════════════════════════════════════════════════════
@alertes_bp.route('/generer')
def generer():
    mysql = get_db()
    cur = mysql.connection.cursor()

    # 1. Récupère le dernier relevé météo
    cur.execute("""
        SELECT * FROM meteo
        ORDER BY date_releve DESC
        LIMIT 1
    """)
    meteo = cur.fetchone()

    if not meteo:
        cur.close()
        return "Aucun relevé météo disponible.", 400

    # 2. Récupère toutes les parcelles
    cur.execute("SELECT * FROM parcelle")
    parcelles = cur.fetchall()

    # 3. Applique les règles métier
    alertes_a_creer = analyser_meteo(meteo)

    nb_alertes = 0

    if alertes_a_creer:
        for parcelle in parcelles:
            for alerte in alertes_a_creer:

                # Vérifie qu'une alerte identique n'existe pas déjà aujourd'hui
                # pour éviter les doublons si on appelle /generer plusieurs fois
                cur.execute("""
                    SELECT id_alerte FROM alerte
                    WHERE parcelle_id = %s
                    AND type = %s
                    AND date_alerte = %s
                """, (parcelle['id_parcelle'], alerte['type'], meteo['date_releve']))

                existe = cur.fetchone()

                if not existe:
                    cur.execute("""
                        INSERT INTO alerte (date_alerte, type, parcelle_id, niveau)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        meteo['date_releve'],
                        alerte['type'],
                        parcelle['id_parcelle'],
                        alerte['niveau']
                    ))
                    nb_alertes += 1

        mysql.connection.commit()

    cur.close()
    return f"{nb_alertes} alerte(s) générée(s) pour le {meteo['date_releve']}.", 200


# ══════════════════════════════════════════════════════
# LIRE TOUTES LES ALERTES
# ══════════════════════════════════════════════════════
@alertes_bp.route('/')
def index():
    mysql = get_db()
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT a.*, p.nom AS nom_parcelle
        FROM alerte a
        JOIN parcelle p ON p.id_parcelle = a.parcelle_id
        ORDER BY a.date_alerte DESC
    """)
    alertes = cur.fetchall()
    cur.close()
    return render_template('alertes/index.html', alertes=alertes)


# ══════════════════════════════════════════════════════
# MARQUER UNE ALERTE COMME LUE
# ══════════════════════════════════════════════════════
@alertes_bp.route('/lire/<int:id>', methods=['POST'])
def marquer_lue(id):
    mysql = get_db()
    cur = mysql.connection.cursor()
    cur.execute("UPDATE alerte SET lu = TRUE WHERE id_alerte = %s", (id,))
    mysql.connection.commit()
    cur.close()
    return {'status': 'ok'}, 200


# ══════════════════════════════════════════════════════
# ALERTES NON LUES (pour le badge dans la navbar)
# ══════════════════════════════════════════════════════
@alertes_bp.route('/non-lues')
def non_lues():
    mysql = get_db()
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT COUNT(*) AS total
        FROM alerte
        WHERE lu = FALSE
    """)
    result = cur.fetchone()
    cur.close()
    return {'total': result['total']}, 200 