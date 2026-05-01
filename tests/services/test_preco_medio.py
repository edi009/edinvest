from datetime import date
from decimal import Decimal

from edinvest.domain.operacao import Operacao, TipoOperacao
from edinvest.services.preco_medio import calcular_posicao, calcular_resultados_vendas


def _op(tipo, qty, preco, taxas="0", data=date(2024, 1, 1), id_suffix="1"):
    return Operacao(
        id=f"op{id_suffix}",
        portfolio_id="p1",
        ticker="PETR4",
        tipo=tipo,
        data=data,
        quantidade=Decimal(str(qty)),
        preco_unitario=Decimal(str(preco)),
        taxas=Decimal(str(taxas)),
    )


def test_empty_operacoes_returns_zero_posicao():
    pos = calcular_posicao([])
    assert pos.quantidade == Decimal("0")
    assert pos.preco_medio == Decimal("0")


def test_single_compra_pm():
    # PM = (100 * 10.00 + 5.00) / 100 = 1005 / 100 = 10.05
    ops = [_op(TipoOperacao.COMPRA, 100, "10.00", "5.00")]
    pos = calcular_posicao(ops)
    assert pos.quantidade == Decimal("100")
    assert pos.preco_medio == Decimal("10.05")


def test_duas_compras_pm_ponderado():
    # Compra 1: custo=1005, qty=100
    # Compra 2: custo=1005+600+3=1608, qty=150  → PM=1608/150=10.72
    ops = [
        _op(TipoOperacao.COMPRA, 100, "10.00", "5.00", date(2024, 1, 1), "1"),
        _op(TipoOperacao.COMPRA, 50, "12.00", "3.00", date(2024, 1, 2), "2"),
    ]
    pos = calcular_posicao(ops)
    assert pos.quantidade == Decimal("150")
    assert pos.preco_medio == Decimal("10.72")


def test_venda_parcial_pm_inalterado():
    ops = [
        _op(TipoOperacao.COMPRA, 100, "10.00", "5.00", date(2024, 1, 1), "1"),
        _op(TipoOperacao.VENDA, 40, "15.00", "2.00", date(2024, 1, 2), "2"),
    ]
    pos = calcular_posicao(ops)
    assert pos.quantidade == Decimal("60")
    assert pos.preco_medio == Decimal("10.05")  # PM unchanged by sell


def test_venda_total_qty_zero():
    ops = [
        _op(TipoOperacao.COMPRA, 100, "10.00", "5.00", date(2024, 1, 1), "1"),
        _op(TipoOperacao.VENDA, 100, "15.00", "5.00", date(2024, 1, 2), "2"),
    ]
    pos = calcular_posicao(ops)
    assert pos.quantidade == Decimal("0")
    assert pos.preco_medio == Decimal("0")


def test_venda_lucro_positivo():
    # PM = 10.05; lucro = (14.00 - 10.05) * 60 - 4.00 = 233.00
    ops = [
        _op(TipoOperacao.COMPRA, 100, "10.00", "5.00", date(2024, 1, 1), "1"),
        _op(TipoOperacao.VENDA, 60, "14.00", "4.00", date(2024, 1, 2), "2"),
    ]
    resultados = calcular_resultados_vendas(ops)
    assert len(resultados) == 1
    assert resultados[0].lucro_prejuizo == Decimal("233.00")


def test_venda_prejuizo_negativo():
    # PM = 10.00; lucro = (8.00 - 10.00) * 50 = -100.00
    ops = [
        _op(TipoOperacao.COMPRA, 100, "10.00", "0", date(2024, 1, 1), "1"),
        _op(TipoOperacao.VENDA, 50, "8.00", "0", date(2024, 1, 2), "2"),
    ]
    resultados = calcular_resultados_vendas(ops)
    assert resultados[0].lucro_prejuizo == Decimal("-100.00")


def test_resultado_venda_campos():
    ops = [
        _op(TipoOperacao.COMPRA, 100, "10.00", "0", date(2024, 1, 1), "1"),
        _op(TipoOperacao.VENDA, 50, "12.00", "2.00", date(2024, 1, 2), "2"),
    ]
    r = calcular_resultados_vendas(ops)[0]
    assert r.preco_venda == Decimal("12.00")
    assert r.preco_medio == Decimal("10.00")
    assert r.quantidade_vendida == Decimal("50")
    assert r.taxas == Decimal("2.00")


def test_bonificacao_dilui_pm():
    # custo_total=1005 stays; qty=110; PM=1005/110
    ops = [
        _op(TipoOperacao.COMPRA, 100, "10.00", "5.00", date(2024, 1, 1), "1"),
        _op(TipoOperacao.BONIFICACAO, 10, "0", "0", date(2024, 1, 2), "2"),
    ]
    pos = calcular_posicao(ops)
    assert pos.quantidade == Decimal("110")
    expected = Decimal("1005") / Decimal("110")
    assert pos.preco_medio == expected


def test_desdobramento_2_para_1():
    # custo_total=2005; qty=100*2=200; PM=2005/200=10.025
    ops = [
        _op(TipoOperacao.COMPRA, 100, "20.00", "5.00", date(2024, 1, 1), "1"),
        _op(TipoOperacao.DESDOBRAMENTO, 2, "0", "0", date(2024, 1, 2), "2"),
    ]
    pos = calcular_posicao(ops)
    assert pos.quantidade == Decimal("200")
    assert pos.preco_medio == Decimal("10.025")


def test_grupamento_10_para_1():
    # custo_total=502; qty=100/10=10; PM=502/10=50.20
    ops = [
        _op(TipoOperacao.COMPRA, 100, "5.00", "2.00", date(2024, 1, 1), "1"),
        _op(TipoOperacao.GRUPAMENTO, 10, "0", "0", date(2024, 1, 2), "2"),
    ]
    pos = calcular_posicao(ops)
    assert pos.quantidade == Decimal("10")
    assert pos.preco_medio == Decimal("50.20")


def test_operacoes_fora_de_ordem_sorted_by_date():
    # Venda before compra in list, but compra has earlier date
    ops = [
        _op(TipoOperacao.VENDA, 50, "12.00", "0", date(2024, 1, 3), "2"),
        _op(TipoOperacao.COMPRA, 100, "10.00", "0", date(2024, 1, 1), "1"),
    ]
    pos = calcular_posicao(ops)
    assert pos.quantidade == Decimal("50")
    assert pos.preco_medio == Decimal("10.00")


def test_multiplas_vendas_resultados():
    ops = [
        _op(TipoOperacao.COMPRA, 100, "10.00", "0", date(2024, 1, 1), "1"),
        _op(TipoOperacao.VENDA, 30, "12.00", "0", date(2024, 1, 2), "2"),
        _op(TipoOperacao.VENDA, 30, "15.00", "0", date(2024, 1, 3), "3"),
    ]
    resultados = calcular_resultados_vendas(ops)
    assert len(resultados) == 2
    # 1st: (12-10)*30 = 60
    # 2nd: (15-10)*30 = 150
    assert resultados[0].lucro_prejuizo == Decimal("60")
    assert resultados[1].lucro_prejuizo == Decimal("150")
