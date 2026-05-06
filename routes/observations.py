from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app

observations_bp = Blueprint('observations', __name__, url_prefix='/observations')

from flask_mysqldb import MySQL

def get_db():
    from app import mysql
    return mysql

# ── Lire toutes les observations ───────────────────────
@observations_bp.route('/')
def index():
    mysql = get_db()
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT o.*, p.nom AS nom_parcelle
        FROM observation o
        JOIN parcelle p ON p.id_parcelle = o.parcelle_id
        ORDER BY o.date_obs DESC
    """)
    observations = cur.fetchall()
    cur.close()
    return render_template('observations/index.html', observations=observations)

# ── Ajouter une observation ────────────────────────────
@observations_bp.route('/ajouter', methods=['GET', 'POST'])
def ajouter():
    mysql = get_db()
    cur = mysql.connection.cursor()

    if request.method == 'POST':
        date_obs    = request.form['date_obs']
        etat        = request.form['etat']
        commentaire = request.form['commentaire']
        parcelle_id = request.form['parcelle_id']

        cur.execute("""
            INSERT INTO observation (date_obs, etat, commentaire, parcelle_id, id_user)
            VALUES (%s, %s, %s, %s, %s)
        """, (date_obs, etat, commentaire, parcelle_id, 1))
        mysql.connection.commit()
        cur.close()
        flash('Observation ajoutée !', 'success')
        return redirect(url_for('observations.index'))

    cur.execute("SELECT id_parcelle, nom FROM parcelle")
    parcelles = cur.fetchall()
    cur.close()
    return render_template('observations/form.html', observation=None, parcelles=parcelles)

# ── Supprimer une observation ──────────────────────────
@observations_bp.route('/supprimer/<int:id>', methods=['POST'])
def supprimer(id):
    mysql = get_db()
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM observation WHERE id_observation = %s", (id,))
    mysql.connection.commit()
    cur.close()
    flash('Observation supprimée.', 'warning')
    return redirect(url_for('observations.index'))