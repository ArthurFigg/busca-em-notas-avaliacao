"""Refaz os números do estudo a partir dos CSV da pasta dados/. Só biblioteca padrão."""

import csv
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean

DADOS = Path(__file__).parent / "dados"
SORTEIOS = 5000
COMPARACOES = (
    ("busca", "busca+indice"),
    ("busca", "busca+pista"),
    ("busca", "busca+indice+pista"),
    ("busca+indice", "busca+indice+pista"),
    ("busca+pista", "busca+indice+pista"),
    ("busca+pista", "busca+indice"),
)


def ler(nome: str) -> list[dict[str, str]]:
    with (DADOS / nome).open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def variacao(pares: list[tuple[float, float]]) -> float:
    """Quanto o total muda de A para B, em %. Negativo é economia."""
    total_a = sum(a for a, _ in pares)
    total_b = sum(b for _, b in pares)
    return 100 * (total_b / total_a - 1)


def faixa(pares: list[tuple[float, float]], semente: int = 1) -> tuple[float, float]:
    """Faixa de 95%: sorteia as perguntas com repetição e refaz a conta.

    O sorteio é por pergunta, com os dois jeitos juntos, porque eles
    responderam à mesma pergunta (comparação pareada).
    """
    sorteio = random.Random(semente)
    valores = sorted(
        variacao(sorteio.choices(pares, k=len(pares))) for _ in range(SORTEIOS)
    )
    corte = round(SORTEIOS * 0.025)
    return valores[corte], valores[-corte - 1]


def pode_ser_acaso(limites: tuple[float, float]) -> bool:
    """A faixa que passa pelo zero não permite dizer que houve diferença."""
    return limites[0] <= 0 <= limites[1]


def parear(
    linhas: list[dict[str, str]], jeito_a: str, jeito_b: str
) -> list[tuple[float, float]]:
    por_jeito: dict[str, dict[str, float]] = defaultdict(dict)
    for linha in linhas:
        por_jeito[linha["jeito"]][linha["pergunta"]] = float(linha["tokens"])
    a, b = por_jeito[jeito_a], por_jeito[jeito_b]
    if a.keys() != b.keys():
        raise ValueError(f"'{jeito_a}' e '{jeito_b}' têm perguntas diferentes")
    return [(a[p], b[p]) for p in sorted(a)]


def concordancia(linhas: list[dict[str, str]], regra: str) -> int:
    """Em quantas respostas os dois corretores deram a mesma nota."""
    return sum(li[f"corretor1_{regra}"] == li[f"corretor2_{regra}"] for li in linhas)


def mostrar_gasto() -> None:
    linhas = ler("gasto_gemini.csv")
    print("GASTO POR PERGUNTA (Gemini, 42 perguntas)")
    for jeito in ("busca", "busca+indice", "busca+pista", "busca+indice+pista"):
        grupo = [li for li in linhas if li["jeito"] == jeito]
        tokens = mean(float(li["tokens"]) for li in grupo)
        voltas = mean(float(li["voltas"]) for li in grupo)
        certas = sum(li["nota"] == "certo" for li in grupo)
        milhar = f"{tokens:,.0f}".replace(",", ".")
        print(
            f"  {jeito:<20}{milhar:>9} tokens  {voltas:.1f} voltas"
            f"  {certas} de {len(grupo)} certas"
        )
    print("\nCOMPARAÇÕES")
    for jeito_a, jeito_b in COMPARACOES:
        pares = parear(linhas, jeito_a, jeito_b)
        limites = faixa(pares)
        aviso = "  pode ser acaso" if pode_ser_acaso(limites) else ""
        print(
            f"  {jeito_a} -> {jeito_b}: {variacao(pares):+.1f}%"
            f" [{limites[0]:+.1f}; {limites[1]:+.1f}]{aviso}"
        )


def mostrar_apontar() -> None:
    linhas = ler("apontar.csv")
    print("\nAPONTAR A NOTA VENDO SÓ UMA LISTA (39 perguntas, 3 rodadas)")
    for jeito in ("nomes", "nomes+pista", "indice", "indice+pista"):
        rodadas = []
        for rodada in ("1", "2", "3"):
            grupo = [li for li in linhas if (li["jeito"], li["rodada"]) == (jeito, rodada)]
            rodadas.append(sum(int(li["acertou"]) for li in grupo))
        print(f"  {jeito:<14}{rodadas}")


def mostrar_correcao() -> None:
    linhas = ler("correcao_claude.csv")
    print("\nDOIS CORRETORES, MESMA NOTA (Claude, 504 respostas)")
    for regra in ("sem_regra", "com_regra"):
        print(f"  {regra}: {concordancia(linhas, regra)} de {len(linhas)}")


if __name__ == "__main__":
    mostrar_gasto()
    mostrar_apontar()
    mostrar_correcao()
