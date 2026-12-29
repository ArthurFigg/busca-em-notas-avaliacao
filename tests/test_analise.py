import pytest

import analise


def test_variacao_negativa_quando_o_segundo_gasta_menos():
    assert analise.variacao([(100, 80), (100, 60)]) == pytest.approx(-30)


def test_faixa_sem_diferenca_nenhuma_fica_no_zero():
    assert analise.faixa([(100, 100)] * 10) == (0, 0)


def test_faixa_e_igual_com_a_mesma_semente():
    pares = [(100, 90), (120, 130), (80, 60)]
    assert analise.faixa(pares, 7) == analise.faixa(pares, 7)


@pytest.mark.parametrize(
    ("limites", "esperado"), [((-5, 3), True), ((-9, -2), False), ((1, 4), False)]
)
def test_pode_ser_acaso_so_quando_a_faixa_passa_pelo_zero(limites, esperado):
    assert analise.pode_ser_acaso(limites) is esperado


def test_parear_recusa_perguntas_diferentes():
    linhas = [
        {"jeito": "a", "pergunta": "P1", "tokens": "10"},
        {"jeito": "b", "pergunta": "P2", "tokens": "10"},
    ]
    with pytest.raises(ValueError, match="perguntas diferentes"):
        analise.parear(linhas, "a", "b")


@pytest.mark.parametrize(
    ("jeito", "publicado"),
    [("busca+indice", -22), ("busca+pista", -26), ("busca+indice+pista", -32)],
)
def test_dados_dao_a_economia_publicada_no_jardim(jeito, publicado):
    linhas = analise.ler("gasto_gemini.csv")
    pares = analise.parear(linhas, "busca", jeito)
    assert len(pares) == 42
    assert round(analise.variacao(pares)) == publicado
    assert not analise.pode_ser_acaso(analise.faixa(pares))


def test_dados_dao_a_concordancia_publicada_no_jardim():
    linhas = analise.ler("correcao_claude.csv")
    assert len(linhas) == 504
    assert analise.concordancia(linhas, "sem_regra") == 422
    assert analise.concordancia(linhas, "com_regra") == 492
