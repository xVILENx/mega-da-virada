![Mega da Virada em dados: 18 sorteios, 108 números e uma pergunta, existe padrão?](imagens/capa.png)

![Python: 3](imagens/selo-1.svg) ![pandas: dados](imagens/selo-2.svg) ![scikit-learn: modelos](imagens/selo-3.svg) ![sorteios: 18](imagens/selo-4.svg) ![período: 2008 a 2025](imagens/selo-5.svg)

Um estudo de ciência de dados sobre os números sorteados na Mega da Virada, com um painel interativo para explorar os resultados.

> **A resposta curta:** não há padrão. O **10** e o **33** foram os que mais saíram, mas a diferença é do tamanho que o puro acaso costuma produzir.

[Painel](#painel-interativo) · [Resultados](#o-que-os-dados-mostram) · [Método](#como-o-estudo-foi-feito) · [Arquivos](#o-que-há-neste-repositório) · [Reproduzir](#refaça-a-análise)

## Em números

| 18 | 108 | 10 e 33 | 6 | 0 de 17 |
|:---:|:---:|:---:|:---:|:---:|
| sorteios analisados | números sorteados | os mais frequentes, 5 vezes cada | números que nunca saíram | testes que encontraram padrão |

## Painel interativo

![Painel com a cartela de 60 números, a contagem regressiva e os jogos salvos](imagens/painel.png)

Filtre os anos, monte e confira jogos, explore o boxplot e simule um milhão de anos de apostas.

**Para abrir:** use o link do site na seção **About**, no topo desta página. Se preferir, baixe o arquivo `index.html` e dê dois cliques.

## O que os dados mostram

### Alguns números saem mais, e isso é normal

![Quantas vezes cada um dos 60 números saiu](estudo/frequencia.png)

Em média, cada número deveria sair 1,8 vez. Em sorteios simulados, algum número chega a 5 vezes ou mais em cerca de 86% dos casos.

<details>
<summary><b>Ver a tabela de frequências</b></summary>

| Saiu | Números | Quantidade | Esperado |
|---|---|---|---|
| 4 ou 5 vezes | 05, 10, 33 | 3 | 5,9 |
| 3 vezes | 01, 03, 11, 17, 20, 32, 34, 36, 41, 51, 56, 58, 59 | 13 | 10,1 |
| 2 vezes | 02, 04, 12, 18, 21, 22, 24, 29, 35, 37, 38, 40, 42, 46, 50, 53, 57 | 17 | 17,0 |
| 1 vez | 06, 09, 13, 14, 15, 16, 19, 23, 25, 26, 27, 30, 31, 43, 45, 47, 48, 49, 52, 55, 60 | 21 | 18,0 |
| Nunca | 07, 08, 28, 39, 44, 54 | 6 | 9,0 |

"Esperado" é quantos números o acaso colocaria, em média, em cada grupo.

</details>

### Os números se espalham pela cartela toda

![Boxplot dos 108 números sorteados](estudo/boxplot_dezenas.png)

A caixa guarda a metade central dos números, de 13,75 a 43,5. Num sorteio justo, ela iria de 15,75 a 45,25, quase o mesmo.

<details>
<summary><b>Ver média, mediana e moda</b></summary>

| Medida | 108 números sorteados | Teórico para os números | Soma de cada sorteio | Teórico para a soma |
|---|---|---|---|---|
| Média | 29,68 | 30,5 | 178,06 | 183 |
| Mediana | 32 | 30,5 | 174,5 | 183 |
| Moda | 10 e 33 (5 vezes) | não há | 208 (2 vezes) | sem uso prático |

</details>

### Os anos não contam uma história

O valor-p é a chance de o acaso produzir um resultado pelo menos tão diferente do esperado. Abaixo de 0,05 costuma chamar atenção. Aqui, o menor dos 17 foi 0,25.

| Pergunta | Observado | Esperado no acaso | Valor-p |
|---|---|---|---|
| As frequências fogem do equilíbrio? | índice 43,1 | 54,0 | 0,89 |
| Números se repetem no ano seguinte? | 8 repetições | 10,2 | 0,57 |
| A soma sobe ou desce com os anos? | correlação -0,28 | 0 | 0,25 |
| Os pares predominam? | 53 de 108 | 54 | 0,92 |
| Números de 1 a 30 predominam? | 52 de 108 | 54 | 0,76 |

### Apostar nos favoritos não ajuda

O teste usou só os sorteios anteriores para prever cada ano, de 2011 a 2025.

| Estratégia | Acertos por jogo |
|---|:---:|
| Escolha ao acaso (valor teórico) | **0,60** |
| Os que mais saíram | 0,54 |
| Os que menos saíram | 0,73 |
| Regressão logística | 0,46 |
| Random forest | 0,55 |

Os menos sorteados parecem melhores, mas a diferença é compatível com o acaso (valor-p 0,22).

## Como o estudo foi feito

1. **Coleta:** os 18 resultados foram conferidos em pelo menos quatro fontes cada.
2. **Exploração:** frequências, média, mediana, moda e boxplot.
3. **Testes:** 200 mil histórias simuladas mostram o que o acaso produziria.
4. **Previsão:** estratégias e modelos foram testados no passado, sem ver o futuro.
5. **Revisão:** as contas principais foram refeitas com um código independente.

O [relatório completo](estudo/relatorio.md) explica cada técnica em linguagem simples.

## O que há neste repositório

| Arquivo | Conteúdo |
|---|---|
| [`index.html`](index.html) | Painel interativo |
| [`relatorio.md`](estudo/relatorio.md) | Relatório didático |
| [`resultados.csv`](estudo/resultados.csv) | Os 18 sorteios |
| [`fontes.md`](estudo/fontes.md) | Fontes e conferência dos dados |
| [`analise.py`](estudo/analise.py) | Testes, simulações e modelos |
| [`descritivas.py`](estudo/descritivas.py) | Medidas e gráficos |
| [`jogos.py`](estudo/jogos.py) | Geração dos 10 jogos do estudo |

## Refaça a análise

```bash
pip install -r requirements.txt
cd estudo
python analise.py
python descritivas.py
python jogos.py
```

Leva cerca de um minuto.

## Limites

- São só 18 sorteios: apenas um desvio enorme seria detectado.
- Os dados vêm de fontes secundárias, listadas em [`fontes.md`](estudo/fontes.md).
- Algumas fontes não contam 2008 como edição da Mega da Virada. Sem esse ano, a conclusão é a mesma.

---

Projeto pessoal e educativo, sem vínculo com a Caixa. Toda aposta simples tem a mesma chance de acertar os seis números: 1 em 50.063.860. Jogue com responsabilidade.
