"""Ferramentas financeiras. Nada aqui é salvo no banco de dados:
o usuário envia o formulário, o Python calcula e a página mostra o resultado."""

from flask import Blueprint, render_template, request

bp = Blueprint("calculos", __name__)


def calcular_irpf(salario_bruto):
    """Calcula o desconto estimado de IRPF (tabela progressiva mensal).

    Cada faixa tem: limite do salário, alíquota e parcela a deduzir.
    Fórmula: desconto = salário * alíquota - parcela a deduzir.
    (Cálculo simplificado: não considera INSS nem dependentes.)
    """
    faixas = [
        (2428.80, 0.0, 0.0),
        (2826.65, 0.075, 182.16),
        (3751.05, 0.15, 394.16),
        (4664.68, 0.225, 675.49),
        (float("inf"), 0.275, 908.73),
    ]

    for limite, aliquota, parcela in faixas:
        if salario_bruto <= limite:
            desconto = salario_bruto * aliquota - parcela
            return round(max(desconto, 0), 2), aliquota * 100


def calcular_decimo_terceiro(salario_base, meses):
    """13º proporcional aproximado = salário / 12 * meses trabalhados."""
    return round(salario_base / 12 * meses, 2)


@bp.route("/painel", methods=("GET", "POST"))
def painel():
    irpf = None
    decimo = None

    if request.method == "POST":
        # o campo escondido "tipo" diz qual formulário foi enviado
        if request.form["tipo"] == "irpf":
            salario = float(request.form["salario"])
            desconto, aliquota = calcular_irpf(salario)
            irpf = {"salario": salario, "desconto": desconto, "aliquota": aliquota}

        elif request.form["tipo"] == "decimo":
            salario = float(request.form["salario"])
            meses = int(request.form["meses"])
            valor = calcular_decimo_terceiro(salario, meses)
            decimo = {"salario": salario, "meses": meses, "valor": valor}

    return render_template("calculos/index.html", irpf=irpf, decimo=decimo)
