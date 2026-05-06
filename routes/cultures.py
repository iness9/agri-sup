from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app

cultures_bp = Blueprint('cultures', __name__, url_prefix='/cultures')

from flask_mysqldb import MySQL

def get_db():
    from app import mysql
    return mysql

# ── Lire toutes les cultures ───────────────────────────
@cultures_bp.route('/')
def index():
    mysql = get_db()
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT c.*, p.nom AS nom_parcelle, p.localisation
        FROM culture c
        JOIN parcelle p ON p.id_parcelle = c.id_parcelle
        ORDER BY c.date_semis DESC
    """)
    cultures = cur.fetchall()
    cur.close()
    return render_template('cultures/index.html', cultures=cultures)

# ── Ajouter une culture ────────────────────────────────
@cultures_bp.route('/ajouter', methods=['GET', 'POST'])
def ajouter():
    mysql = get_db()
    cur = mysql.connection.cursor()

    if request.method == 'POST':
        type_culture       = request.form['type']
        date_semis         = request.form['date_semis']
        date_recolte_prev  = request.form['date_recolte_prev']
        stade_phenologique = request.form['stade_phenologique']
        id_parcelle        = request.form['id_parcelle']

        cur.execute("""
            INSERT INTO culture (type, date_semis, date_recolte_prev, stade_phenologique, id_parcelle)
            VALUES (%s, %s, %s, %s, %s)
        """, (type_culture, date_semis, date_recolte_prev, stade_phenologique, id_parcelle))
        mysql.connection.commit()
        cur.close()
        flash('Culture ajoutée avec succès !', 'success')
        return redirect(url_for('cultures.index'))

    # Récupère les parcelles pour le formulaire (select)
    cur.execute("SELECT id_parcelle, nom FROM parcelle")
    parcelles = cur.fetchall()
    cur.close()
    return render_template('cultures/form.html', culture=None, parcelles=parcelles)

# ── Modifier une culture ───────────────────────────────
@cultures_bp.route('/modifier/<int:id>', methods=['GET', 'POST'])
def modifier(id):
    mysql = get_db()
    cur = mysql.connection.cursor()

    if request.method == 'POST':
        type_culture       = request.form['type']
        date_semis         = request.form['date_semis']
        date_recolte_prev  = request.form['date_recolte_prev']
        stade_phenologique = request.form['stade_phenologique']
        id_parcelle        = request.form['id_parcelle']

        cur.execute("""
            UPDATE culture
            SET type=%s, date_semis=%s, date_recolte_prev=%s,
                stade_phenologique=%s, id_parcelle=%s
            WHERE id_culture=%s
        """, (type_culture, date_semis, date_recolte_prev, stade_phenologique, id_parcelle, id))
        mysql.connection.commit()
        cur.close()
        flash('Culture modifiée !', 'success')
        return redirect(url_for('cultures.index'))

    cur.execute("SELECT * FROM culture WHERE id_culture = %s", (id,))
    culture = cur.fetchone()
    cur.execute("SELECT id_parcelle, nom FROM parcelle")
    parcelles = cur.fetchall()
    cur.close()
    return render_template('cultures/form.html', culture=culture, parcelles=parcelles)

# ── Supprimer une culture ──────────────────────────────
@cultures_bp.route('/supprimer/<int:id>', methods=['POST'])
def supprimer(id):
    mysql = get_db()
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM culture WHERE id_culture = %s", (id,))
    mysql.connection.commit()
    cur.close()
    flash('Culture supprimée.', 'warning')
    return redirect(url_for('cultures.index'))