from flask import Flask
from flask_mysqldb import MySQL
from config import Config

# Import des blueprints (tes routes)
from routes.dashboard    import dashboard_bp
from routes.parcelles    import parcelles_bp
from routes.cultures     import cultures_bp
from routes.observations import observations_bp
from routes.alertes      import alertes_bp
from routes.meteo        import meteo_bp

# Création de l'app Flask
app = Flask(__name__)
app.config.from_object(Config)

# Connexion MySQL
mysql = MySQL(app)

# Enregistrement des routes
app.register_blueprint(dashboard_bp)
app.register_blueprint(parcelles_bp)
app.register_blueprint(cultures_bp)
app.register_blueprint(observations_bp)
app.register_blueprint(alertes_bp)
app.register_blueprint(meteo_bp)

if __name__ == '__main__':
    app.run(debug=True)