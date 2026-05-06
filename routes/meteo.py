from flask import Blueprint, render_template, current_app

meteo_bp = Blueprint('meteo', __name__, url_prefix='/meteo')

from flask_mysqldb import MySQL

def get_db():
    from app import mysql
    return mysql

# ── Lecture seule — pas de CRUD pour la météo ──────────
@meteo_bp.route('/')
def index():
    mysql = get_db()
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT * FROM meteo
        ORDER BY date_releve DESC
    """)
    releves = cur.fetchall()
    cur.close()
    return render_template('meteo/index.html', releves=releves)

# ── Dernier relevé (utilisé par le dashboard) ──────────
@meteo_bp.route('/dernier')
def dernier():
    mysql = get_db()
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT * FROM meteo
        ORDER BY date_releve DESC
        LIMIT 1
    """)
    dernier_releve = cur.fetchone()
    cur.close()
    return render_template('meteo/dernier.html', meteo=dernier_releve)