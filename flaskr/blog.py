import time

from flask import Blueprint, flash, g, redirect, render_template, request, url_for
from werkzeug.exceptions import abort

from .auth import extensao_valida, login_required, salvar_imagem
from .models import Post, db

bp = Blueprint("blog", __name__)


@bp.route("/")
def index():
    """Mostra todos os posts, do mais recente para o mais antigo."""
    posts = Post.query.order_by(Post.created.desc()).all()
    return render_template("blog/index.html", posts=posts)


def get_post(id, check_author=True):
    """Busca um post pelo id (404 se não existir, 403 se não for o autor)."""
    post = db.session.get(Post, id)

    if post is None:
        abort(404, f"Post id {id} doesn't exist.")

    if check_author and post.author_id != g.user.id:
        abort(403)

    return post


@bp.route("/create", methods=("GET", "POST"))
@login_required
def create():
    if request.method == "POST":
        title = request.form["title"]
        body = request.form["body"]
        arquivo = request.files.get("imagem_post")  # imagem (opcional)
        error = None

        if not title:
            error = "Title is required."
        elif arquivo and arquivo.filename and not extensao_valida(arquivo.filename):
            error = "A imagem deve ser png, jpg, jpeg ou gif."

        if error is not None:
            flash(error)
        else:
            imagem = None
            if arquivo and arquivo.filename:
                imagem = salvar_imagem(arquivo, str(int(time.time())))

            post = Post(title=title, body=body, author_id=g.user.id, imagem_post=imagem)
            db.session.add(post)
            db.session.commit()
            return redirect(url_for("blog.index"))

    return render_template("blog/create.html")


@bp.route("/<int:id>/update", methods=("GET", "POST"))
@login_required
def update(id):
    post = get_post(id)

    if request.method == "POST":
        title = request.form["title"]
        body = request.form["body"]
        arquivo = request.files.get("imagem_post")
        error = None

        if not title:
            error = "Title is required."
        elif arquivo and arquivo.filename and not extensao_valida(arquivo.filename):
            error = "A imagem deve ser png, jpg, jpeg ou gif."

        if error is not None:
            flash(error)
        else:
            post.title = title
            post.body = body
            # só troca a imagem se o usuário enviou uma nova
            if arquivo and arquivo.filename:
                post.imagem_post = salvar_imagem(arquivo, str(int(time.time())))
            db.session.commit()
            return redirect(url_for("blog.index"))

    return render_template("blog/update.html", post=post)


@bp.route("/<int:id>/delete", methods=("POST",))
@login_required
def delete(id):
    post = get_post(id)
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for("blog.index"))
