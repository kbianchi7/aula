import functools
import os

from flask import (
    Blueprint,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from .models import User, db

bp = Blueprint("auth", __name__, url_prefix="/auth")

# tipos de arquivo aceitos nos uploads
EXTENSOES_PERMITIDAS = {"png", "jpg", "jpeg", "gif"}


def extensao_valida(nome_arquivo):
    return "." in nome_arquivo and nome_arquivo.rsplit(".", 1)[1].lower() in EXTENSOES_PERMITIDAS


def salvar_imagem(arquivo, prefixo):
    """Salva a imagem em static/uploads/ e devolve o nome do arquivo.

    secure_filename remove caracteres perigosos do nome (ex.: "../").
    O prefixo evita que dois arquivos com o mesmo nome se sobrescrevam.
    """
    nome = prefixo + "_" + secure_filename(arquivo.filename)
    arquivo.save(os.path.join(current_app.config["UPLOAD_FOLDER"], nome))
    return nome


def login_required(view):
    """Redireciona para o login quem não estiver logado."""

    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for("auth.login"))
        return view(**kwargs)

    return wrapped_view


@bp.before_app_request
def load_logged_in_user():
    """Antes de cada requisição, carrega o usuário logado em g.user."""
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
    else:
        g.user = db.session.get(User, user_id)


@bp.route("/register", methods=("GET", "POST"))
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        arquivo = request.files.get("avatar")  # foto de perfil (opcional)
        error = None

        if not username:
            error = "Username is required."
        elif not password:
            error = "Password is required."
        elif User.query.filter_by(username=username).first() is not None:
            error = f"User {username} is already registered."
        elif arquivo and arquivo.filename and not extensao_valida(arquivo.filename):
            error = "A foto deve ser png, jpg, jpeg ou gif."

        if error is None:
            avatar = None
            if arquivo and arquivo.filename:
                avatar = salvar_imagem(arquivo, username)

            novo_usuario = User(
                username=username,
                password=generate_password_hash(password),
                avatar=avatar,
            )
            db.session.add(novo_usuario)
            db.session.commit()
            return redirect(url_for("auth.login"))

        flash(error)

    return render_template("auth/register.html")


@bp.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        error = None

        user = User.query.filter_by(username=username).first()

        if user is None:
            error = "Incorrect username."
        elif not check_password_hash(user.password, password):
            error = "Incorrect password."

        if error is None:
            session.clear()
            session["user_id"] = user.id
            return redirect(url_for("index"))

        flash(error)

    return render_template("auth/login.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))
