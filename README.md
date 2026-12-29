# Qual peça ajuda uma IA a achar a nota certa?

Um estudo pequeno de avaliação de IA. Uma IA respondeu às mesmas 42 perguntas sobre uma pasta com 72 notas, de quatro jeitos diferentes. Aqui estão os números, a análise e os testes.

**Resultado:** um índice em texto puro economizou quase o mesmo que um RAG.

| Como a IA procurou | Tokens por pergunta | Contra só a busca | Faixa de 95% |
|---|---|---|---|
| Só a busca por palavras | 82.242 | – | – |
| Busca + índice | 63.873 | **-22%** | -28% a -17% |
| Busca + pista do RAG | 60.855 | **-26%** | -34% a -17% |
| Busca + índice + pista | 55.891 | **-32%** | -38% a -26% |

- **Índice:** um arquivo com uma linha por nota, dizendo o que há nela.
- **Pista do RAG:** três trechos parecidos com a pergunta, entregues antes de a IA começar.

A diferença entre o índice e a pista pode ser acaso. Nos quatro jeitos a IA acertou as 42 perguntas, então este teste mede **gasto**, e não qual jeito responde melhor.

## Refazer as contas

Precisa de Python 3.11 ou mais novo. A análise não usa nenhuma biblioteca de fora.

```bash
python analise.py
uv run pytest
```

Os testes conferem as funções e também se os dados ainda dão os números publicados.

## Como foi medido

- **Uma mudança por vez:** mesma pergunta, mesmo modelo e mesmo pedido. Só muda a peça testada.
- **Conversa nova para cada pergunta.**
- **Comparação pareada:** cada pergunta é comparada com ela mesma no outro jeito.
- **Faixa de 95%:** as perguntas são sorteadas de novo, com repetição, 5.000 vezes.
- **Correção às cegas:** quem corrige é outra IA, que não sabe qual jeito gerou a resposta.
- **Controles:** 16 respostas certas e erradas de propósito entram no meio, para testar o corretor.

Numa etapa anterior, com 504 respostas do Claude, dois corretores concordaram em 422. Depois de uma regra escrita para o que é "parcial", concordaram em 492. A regra nasceu depois de ver as primeiras notas.

## Os dados

| Arquivo | O que tem |
|---|---|
| `dados/gasto_gemini.csv` | Tokens, voltas e nota de 168 respostas |
| `dados/apontar.csv` | 39 perguntas em que a IA só via uma lista e apontava a nota, em 3 rodadas |
| `dados/correcao_claude.csv` | As notas dos dois corretores, antes e depois da regra |

As perguntas, as respostas e as notas são pessoais e não estão aqui. Por isso dá para refazer a análise, mas não as conversas.

## Limites

- Uma pasta pequena, um modelo e uma rodada por jeito no teste de gasto.
- As rodadas com índice foram feitas depois das outras.
- O índice ia colado no começo da conversa. Se a IA tiver de abrir o arquivo, gasta uma volta a mais.
- Ninguém de fora refez o estudo.

## Quem fez o quê

Escolhi o problema, contestei conclusões, decidi o que cortar e o que o estudo deveria responder. O código foi escrito com IA, que também rodou e corrigiu as conversas.

Feito por [Arthur Malagris](https://github.com/ArthurFigg).
