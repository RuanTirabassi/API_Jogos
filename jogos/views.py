import json

from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from .models import Jogo

ANO_MINIMO = 1950
ANO_MAXIMO = 2100


def jogo_para_dict(jogo):
    return {
        "id": jogo.id,
        "nome": jogo.nome,
        "plataforma": jogo.plataforma,
        "ano": jogo.ano,
        "nota": jogo.nota,
        "zerado": jogo.zerado,
    }


def converter_inteiro(valor):
    # aceita 2020 ou "2020"; devolve None para "abc", 7.5, true/false ou null
    if isinstance(valor, bool) or valor is None:
        return None
    if isinstance(valor, float):
        return int(valor) if valor.is_integer() else None
    try:
        return int(str(valor).strip())
    except ValueError:
        return None


def validar_jogo(dados, obrigatorios):
    """Confere os campos enviados. Devolve a mensagem de erro ou None se estiver tudo certo."""
    for campo in obrigatorios:
        if dados.get(campo) is None or str(dados.get(campo)).strip() == "":
            return f"O campo {campo} é obrigatório."

    for campo in ["nome", "plataforma"]:
        if campo in dados:
            if not isinstance(dados[campo], str):
                return f"O campo {campo} deve ser um texto."
            if dados[campo].strip() == "":
                return f"O campo {campo} não pode ficar vazio."

    if "nome" in dados and len(dados["nome"].strip()) > 200:
        return "O nome pode ter no máximo 200 caracteres."
    if "plataforma" in dados and len(dados["plataforma"].strip()) > 100:
        return "A plataforma pode ter no máximo 100 caracteres."

    if "ano" in dados:
        ano = converter_inteiro(dados["ano"])
        if ano is None:
            return "O campo ano deve ser um número inteiro."
        if not ANO_MINIMO <= ano <= ANO_MAXIMO:
            return f"O ano deve estar entre {ANO_MINIMO} e {ANO_MAXIMO}."

    if "nota" in dados:
        nota = converter_inteiro(dados["nota"])
        if nota is None or not 0 <= nota <= 10:
            return "A nota deve ser um número inteiro de 0 a 10."

    if "zerado" in dados and not isinstance(dados["zerado"], bool):
        return "O campo zerado deve ser true ou false."

    return None


def ler_json(request):
    """Lê o corpo da requisição. Devolve (dados, None) ou (None, resposta de erro)."""
    try:
        dados = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, JsonResponse({"erro": "JSON inválido."}, status=400)

    if not isinstance(dados, dict):
        return None, JsonResponse(
            {"erro": "Envie os dados do jogo em um objeto JSON."}, status=400
        )
    return dados, None


@csrf_exempt
def jogos(request):
    if request.method == "GET":
        lista = []
        for jogo in Jogo.objects.all().order_by("nome"):
            lista.append(jogo_para_dict(jogo))
        return JsonResponse({"jogos": lista})

    if request.method == "POST":
        dados, erro = ler_json(request)
        if erro:
            return erro

        mensagem = validar_jogo(dados, ["nome", "plataforma", "ano"])
        if mensagem:
            return JsonResponse({"erro": mensagem}, status=400)

        nota = dados.get("nota")
        jogo = Jogo.objects.create(
            nome=dados["nome"].strip(),
            plataforma=dados["plataforma"].strip(),
            ano=converter_inteiro(dados["ano"]),
            nota=converter_inteiro(nota) if nota is not None else 0,
            zerado=dados.get("zerado", False),
        )
        return JsonResponse(jogo_para_dict(jogo), status=201)

    return JsonResponse({"erro": "Método não permitido."}, status=405)


@csrf_exempt
def jogo_detalhe(request, id):
    try:
        jogo = Jogo.objects.get(id=id)
    except Jogo.DoesNotExist:
        return JsonResponse({"erro": "Jogo não encontrado."}, status=404)

    if request.method == "GET":
        return JsonResponse(jogo_para_dict(jogo))

    if request.method == "PUT":
        dados, erro = ler_json(request)
        if erro:
            return erro

        mensagem = validar_jogo(dados, [])
        if mensagem:
            return JsonResponse({"erro": mensagem}, status=400)

        if "nome" in dados:
            jogo.nome = dados["nome"].strip()
        if "plataforma" in dados:
            jogo.plataforma = dados["plataforma"].strip()
        if "ano" in dados:
            jogo.ano = converter_inteiro(dados["ano"])
        if "nota" in dados:
            jogo.nota = converter_inteiro(dados["nota"])
        if "zerado" in dados:
            jogo.zerado = dados["zerado"]
        jogo.save()
        return JsonResponse(jogo_para_dict(jogo))

    if request.method == "DELETE":
        jogo.delete()
        return HttpResponse(status=204)

    return JsonResponse({"erro": "Método não permitido."}, status=405)


def pagina(request):
    return render(request, "jogos/index.html")
