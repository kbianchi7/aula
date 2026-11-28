from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

# objeto que representa o banco de dados (é iniciado em __init__.py)
db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    # guarda só o NOME do arquivo da foto de perfil (o arquivo fica em static/uploads)
    avatar = db.Column(db.Text)

    # um usuário tem vários posts; com isso, post.author devolve o usuário
    posts = db.relationship("Post", backref="author")


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    # chave estrangeira: liga o post ao usuário que o criou
    author_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    created = db.Column(db.DateTime, nullable=False, default=datetime.now)
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text)
    # nome do arquivo da imagem do post (o arquivo fica em static/uploads)
    imagem_post = db.Column(db.Text)
