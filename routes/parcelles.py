from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app

parcelles_bp = Blueprint('parcelles', __name__, url_prefix='/parcelles')

from flask_mysqldb import MySQL

def get_db():
    from app import mysql
    return mysql

# ── Lire toutes les parcelles ──────────────────────────
@parcelles_bp.route('/')
def index():
    mysql = get_db()
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT p.*, c.type AS culture_type
        FROM parcelle p
        LEFT JOIN culture c ON c.id_parcelle = p.id_parcelle
    """)
    parcelles = cur.fetchall()
    cur.close()
    return render_template('parcelles/index.html', parcelles=parcelles)

# ── Détail d'une parcelle ──────────────────────────────
@parcelles_bp.route('/<int:id>')
def detail(id):
    mysql = get_db()
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM parcelle WHERE id_parcelle = %s", (id,))
    parcelle = cur.fetchone()
    cur.execute("SELECT * FROM culture WHERE id_parcelle = %s", (id,))
    culture = cur.fetchone()
    cur.execute("""
        SELECT * FROM observation
        WHERE parcelle_id = %s
        ORDER BY date_obs DESC LIMIT 10
    """, (id,))
    observations = cur.fetchall()
    cur.execute("""
        SELECT * FROM alerte
        WHERE parcelle_id = %s
        ORDER BY date_alerte DESC LIMIT 5
    """, (id,))
    alertes = cur.fetchall()
    cur.close()
    return render_template('parcelles/detail.html',
        parcelle=parcelle,
        culture=culture,
        observations=observations,
        alertes=alertes
    )

# ── Ajouter une parcelle ───────────────────────────────
@parcelles_bp.route('/ajouter', methods=['GET', 'POST'])
def ajouter():
    if request.method == 'POST':
        nom          = request.form['nom']
        localisation = request.form['localisation']
        surface_ha   = request.form['surface_ha']
        type_sol     = request.form['type_sol']

        mysql = get_db()
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO parcelle (nom, localisation, surface_ha, type_sol, id_user)
            VALUES (%s, %s, %s, %s, %s)
        """, (nom, localisation, surface_ha, type_sol, 1))
        mysql.connection.commit()
        cur.close()
        flash('Parcelle ajoutée avec succès !', 'success')
        return redirect(url_for('parcelles.index'))

    return render_template('parcelles/form.html', parcelle=None)

# ── Modifier une parcelle ──────────────────────────────
@parcelles_bp.route('/modifier/<int:id>', methods=['GET', 'POST'])
def modifier(id):
    mysql = get_db()
    cur = mysql.connection.cursor()

    if request.method == 'POST':
        nom          = request.form['nom']
        localisation = request.form['localisation']
        surface_ha   = request.form['surface_ha']
        type_sol     = request.form['type_sol']

        cur.execute("""
            UPDATE parcelle
            SET nom=%s, localisation=%s, surface_ha=%s, type_sol=%s
            WHERE id_parcelle=%s
        """, (nom, localisation, surface_ha, type_sol, id))
        mysql.connection.commit()
        cur.close()
        flash('Parcelle modifiée avec succès !', 'success')
        return redirect(url_for('parcelles.index'))

    cur.execute("SELECT * FROM parcelle WHERE id_parcelle = %s", (id,))
    parcelle = cur.fetchone()
    cur.close()
    return render_template('parcelles/form.html', parcelle=parcelle)

# ── Supprimer une parcelle ─────────────────────────────
@parcelles_bp.route('/supprimer/<int:id>', methods=['POST'])
def supprimer(id):
    mysql = get_db()
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM parcelle WHERE id_parcelle = %s", (id,))
    mysql.connection.commit()
    cur.close()
    flash('Parcelle supprimée.', 'warning')
    return redirect(url_for('parcelles.index'))