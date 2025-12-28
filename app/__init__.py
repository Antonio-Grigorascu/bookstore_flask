import os
from flask import Flask, render_template
import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="rootpa55",
    database="BookLibrary",
    auth_plugin='mysql_native_password'
)

def create_app():
    app = Flask(__name__)
    app.secret_key = os.urandom(24)

    from app.controllers.books import books_bp
    app.register_blueprint(books_bp, url_prefix='/books')

    from app.controllers.authors import authors_bp
    app.register_blueprint(authors_bp, url_prefix='/authors')

    from app.controllers.genres import genres_bp
    app.register_blueprint(genres_bp, url_prefix='/genres')

    from app.controllers.subscriptions import subscriptions_bp
    app.register_blueprint(subscriptions_bp, url_prefix='/subscriptions')

    from app.controllers.readers import readers_bp
    app.register_blueprint(readers_bp, url_prefix='/readers')

    from app.controllers.loans import loans_bp
    app.register_blueprint(loans_bp, url_prefix='/loans')


    @app.route('/')
    def index():
        return render_template('Home/index.html')

    return app