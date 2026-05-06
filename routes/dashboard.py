from flask import Blueprint, render_template, current_app

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/')

from flask_mysqldb import MySQL

def get_db():
    from app import mysql
    return mysql

@dashboard_bp.route('/')
def index():
    mysql = get_db()
    cur = mysql.connection.cursor()

    # Nombre total de parcelles
    cur.execute("SELECT COUNT(*) AS total FROM parcelle")
    nb_parcelles = cur.fetchone()['total']

    # Nombre total d'alertes non lues
    cur.execute("SELECT COUNT(*) AS total FROM alerte WHERE lu = FALSE")
    nb_alertes = cur.fetchone()['total']

    # Dernière météo
    cur.execute("SELECT * FROM meteo ORDER BY date_releve DESC LIMIT 1")
    meteo = cur.fetchone()

    # 5 dernières observations
    cur.execute("""
        SELECT o.*, p.nom AS nom_parcelle
        FROM observation o
        JOIN parcelle p ON p.id_parcelle = o.parcelle_id
        ORDER BY o.date_obs DESC LIMIT 5
    """)
    observations = cur.fetchall()

    # 5 dernières alertes
    cur.execute("""
        SELECT a.*, p.nom AS nom_parcelle
        FROM alerte a
        JOIN parcelle p ON p.id_parcelle = a.parcelle_id
        ORDER BY a.date_alerte DESC LIMIT 5
    """)
    alertes = cur.fetchall()

    cur.close()
    return render_template('dashboard.html',
        nb_parcelles=nb_parcelles,
        nb_alertes=nb_alertes,
        meteo=meteo,
        observations=observations,
        alertes=alertes
    )