from datetime import date
from decimal import Decimal

HOJE = date.today().isoformat()


def cadastrar(client, id_externo, descricao, valor):
    return client.post(
        "/transacoes",
        json={
            "id_externo": id_externo,
            "descricao_original": descricao,
            "valor": valor,
            "data": HOJE,
        },
    )


def cadastrar_e_processar(client, id_externo, descricao, valor):
    transacao = cadastrar(client, id_externo, descricao, valor)
    assert transacao.status_code == 201
    return client.post(f"/transacoes/{transacao.json()['id']}/processar")


def categoria_id(client, nome):
    categorias = client.get("/categorias").json()
    return next(c["id"] for c in categorias if c["nome"] == nome)


def test_ct01_traduz_mcdonalds(client):
    r = cadastrar_e_processar(client, "t1", "PAG*MCDONALDS", 32.90)
    assert r.status_code == 201
    assert r.json()["nome_traduzido"] == "McDonald's"
    assert r.json()["categoria"]["nome"] == "Alimentação"


def test_ct02_regra_mais_especifica_vence(client):
    r = cadastrar_e_processar(client, "t1", "UBER EATS SAO PAULO", 45.00)
    assert r.json()["nome_traduzido"] == "Uber Eats"
    assert r.json()["categoria"]["nome"] == "Alimentação"


def test_ct03_desconhecida_vai_para_outros(client):
    r = cadastrar_e_processar(client, "t1", "LOJA XYZ 123", 19.90)
    assert r.json()["nome_traduzido"] == "LOJA XYZ 123"
    assert r.json()["categoria"]["nome"] == "Outros"


def test_ct04_processar_duas_vezes_da_409(client):
    transacao = cadastrar(client, "t1", "NETFLIX.COM", 39.90).json()
    assert client.post(f"/transacoes/{transacao['id']}/processar").status_code == 201
    assert client.post(f"/transacoes/{transacao['id']}/processar").status_code == 409


def test_ct05_transacao_inexistente_da_404(client):
    assert client.post("/transacoes/9999/processar").status_code == 404


def test_ct06_id_externo_repetido_da_409(client):
    assert cadastrar(client, "t1", "SPOTIFY AB", 21.90).status_code == 201
    assert cadastrar(client, "t1", "SPOTIFY AB", 21.90).status_code == 409


def test_ct07_valor_negativo_da_422(client):
    assert cadastrar(client, "t1", "UBER *TRIP", -5).status_code == 422


def test_ct08_alerta_estoura_ao_baixar_o_limite(client):
    cadastrar_e_processar(client, "t1", "PAG*MCDONALDS", 32.90)

    def alimentacao():
        alertas = client.get("/alertas").json()
        return next(a for a in alertas if a["categoria"] == "Alimentação")

    antes = alimentacao()
    assert antes["status"] == "ok"
    assert antes["alerta"] is False

    r = client.put(
        f"/categorias/{categoria_id(client, 'Alimentação')}/limite",
        json={"teto_mensal": 30},
    )
    assert r.status_code == 200

    depois = alimentacao()
    assert depois["status"] == "estourado"
    assert depois["alerta"] is True


def test_ct09_resumo_do_dashboard(client):
    cadastrar_e_processar(client, "t1", "PAG*MCDONALDS", 32.90)
    cadastrar_e_processar(client, "t2", "NETFLIX.COM", 39.90)
    cadastrar_e_processar(client, "t3", "LOJA XYZ 123", 500.00)

    r = client.get("/dashboard/resumo")
    assert r.status_code == 200
    corpo = r.json()
    assert Decimal(corpo["total_gasto"]) == Decimal("572.80")
    assert Decimal(corpo["total_fantasmas"]) == Decimal("72.80")
    assert Decimal(corpo["percentual_fantasmas"]) == Decimal("12.7")
    assert corpo["por_categoria"][0]["categoria"] == "Outros"


def test_ct10_mes_invalido_da_422(client):
    assert client.get("/dashboard/resumo?mes=2026-13").status_code == 422

def cadastrar_e_processar_em(client, id_externo, descricao, valor, data):
    transacao = client.post(
        "/transacoes",
        json={
            "id_externo": id_externo,
            "descricao_original": descricao,
            "valor": valor,
            "data": data,
        },
    )
    assert transacao.status_code == 201
    return client.post(f"/transacoes/{transacao.json()['id']}/processar")


def test_ct11_resumo_agrupa_gastos_fantasmas_por_dia(client):
    cadastrar_e_processar_em(client, "d1", "PAG*MCDONALDS", 32.90, "2025-10-05")
    cadastrar_e_processar_em(client, "d2", "UBER *TRIP", 18.50, "2025-10-05")
    cadastrar_e_processar_em(client, "d3", "NETFLIX.COM", 39.90, "2025-10-12")
    cadastrar_e_processar_em(client, "d4", "LOJA XYZ 123", 500.00, "2025-10-12")  # acima de R$ 50
    cadastrar_e_processar_em(client, "d5", "SPOTIFY AB", 21.90, "2025-11-01")  # outro mês

    r = client.get("/dashboard/resumo?mes=2025-10")
    assert r.status_code == 200
    por_dia = r.json()["por_dia"]

    assert [d["data"] for d in por_dia] == ["2025-10-05", "2025-10-12"]
    assert Decimal(por_dia[0]["total_fantasmas"]) == Decimal("51.40")
    assert por_dia[0]["quantidade"] == 2
    assert Decimal(por_dia[1]["total_fantasmas"]) == Decimal("39.90")
    assert por_dia[1]["quantidade"] == 1


def test_ct12_mes_sem_despesas_tem_por_dia_vazio(client):
    r = client.get("/dashboard/resumo?mes=2025-01")
    assert r.status_code == 200
    assert r.json()["por_dia"] == []