import os

from flask import Flask

from .models import db


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config["SECRET_KEY"] = "dev"
    # banco SQLite; o arquivo é criado na pasta instance/
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///flaskr.sqlite"
    # pasta onde ficam as fotos enviadas pelos usuários
    app.config["UPLOAD_FOLDER"] = os.path.join(app.static_folder, "uploads")

    # garante que as pastas existem
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # liga o banco ao app e cria as tabelas (User e Post) se ainda não existirem
    db.init_app(app)
    with app.app_context():
        db.create_all()

    # registra os blueprints (grupos de rotas)
    from . import auth, blog, calculos

    app.register_blueprint(auth.bp)
    app.register_blueprint(blog.bp)
    app.register_blueprint(calculos.bp)

    # url_for('index') passa a apontar para a página inicial do blog
    app.add_url_rule("/", endpoint="index")

    return app
