# Flaskr com MVC e Bootstrap

Tutorial Flaskr do Flask evoluído com SQLAlchemy, uploads de imagem, Bootstrap 5 e um painel de cálculos.

## Como rodar

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/macOS
pip install -r requirements.txt
flask --app flaskr run --debug
```

## Estrutura (MVC)

- **Model:** `flaskr/models.py` (User e Post)
- **Controller:** `flaskr/auth.py`, `flaskr/blog.py`, `flaskr/calculos.py`
- **View:** `flaskr/templates/` (Bootstrap 5)

## Rotas

- `/` posts em cards
- `/create`, `/<id>/update`, `/<id>/delete` posts com imagem
- `/auth/register`, `/auth/login`, `/auth/logout` usuários com foto de perfil
- `/painel` cálculo de IRPF e 13º salário proporcional
