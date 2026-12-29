# Mega da Virada: fontes e verificação

Consulta em 28/12/2026. Dados em `resultados.csv` (18 sorteios, 2008 a 2025).

## Fontes das dezenas

| Sigla | Fonte | Anos cobertos |
|---|---|---|
| S | https://www.somatematica.com.br/megaVirada.php (também dá concurso, data, ganhadores e valor por aposta) | 2009-2025 |
| N | https://www.nsctotal.com.br/noticias/todos-os-premios-e-ganhadores-da-mega-da-virada (também dá prêmio total) | 2008-2025 |
| B | https://www.band.com.br/noticias/veja-todos-os-premios-e-resultados-desde-a-1-edicao-da-mega-da-virada-202512191638 | 2008-2024 |
| G | https://raw.githubusercontent.com/guilhermeasn/loteria.json/master/data/megasena.json (base de todos os concursos, comparada por programa) | 2008-2023 (vai até o concurso 2797) |
| L | https://bnldata.com.br/historico-de-todos-os-premios-da-mega-da-virada/ | 2008-2023 |
| P | https://www.tribunapr.com.br/noticias/brasil/mega-da-virada-todos-os-numeros-sorteados-e-premios-pagos/ | 2009-2025 |
| C | https://www.correio24horas.com.br/economia/confira-todos-os-resultados-da-mega-da-virada-desde-a-1-edicao-1225 | 2009-2024 |
| M | https://www.megaloterias.com.br/mega-sena/resultados/1035 | 2008 |

| Ano | Concurso | Fontes das dezenas |
|---|---|---|
| 2008 | 1035 | M, N, B, G, L |
| 2009 a 2023 | 1140, 1245, 1350, 1455, 1560, 1665, 1775, 1890, 2000, 2110, 2220, 2330, 2440, 2550, 2670 | S, N, B, G, L, P, C |
| 2024 | 2810 | S, N, B, P, C |
| 2025 | 2955 | S, N, P e https://www.tribunapr.com.br/loterias/resultado-da-mega-sena-2955-seis-apostas-dividem-r-181-milhoes/ e https://www.correio24horas.com.br/brasil/concurso-2955-confira-o-resultado-da-mega-da-virada-de-hoje-1-de-janeiro-de-2026-0126 |

Não houve divergência entre as fontes em nenhuma dezena.

`premio_total_brl` é o valor destinado à sena (valor por aposta x ganhadores, conferido para 2009-2025), sem quina e quadra. Em 2008 é o valor que ficou acumulado.

## Divergências e particularidades

1. **Primeira edição: 2008 ou 2009.** NSC, Band e BNLData contam 2008; Só Matemática, Tribuna PR e Correio começam em 2009. Notícia de 30/12/2008 chama o concurso 1035 de "Mega-Sena especial de fim de ano" (https://bnldata.com.br/mega-sena-especial-de-fim-de-ano-pode-pagar-r-35-milhoes/). A regra de não acumular foi anunciada depois, em 13/01/2009 (https://www.correio24horas.com.br/brasil/mega-sena-tera-novas-regras-para-sorteio-especial-de-fim-de-ano-0109).
2. **2008: o prêmio acumulou.** O NSC diz que o prêmio foi dividido entre as 289 quinas. As contas não confirmam: 289 x R$ 14.028,04 = cerca de R$ 4,05 milhões, e não R$ 37 milhões. O concurso seguinte, 1036 (03/01/2009), pagou R$ 44.550.370,27 a um ganhador da sena (https://www.megaloterias.com.br/mega-sena/resultados/1036). Conclusão por inferência: os R$ 37 milhões passaram para o concurso 1036.
3. **2025: sorteado em 01/01/2026, às 10h**, e não às 22h de 31/12/2025. A Caixa atribuiu o adiamento ao volume de apostas, que causou instabilidade nos sistemas (https://www.cnnbrasil.com.br/economia/entenda-por-que-sorteio-da-mega-da-virada-foi-adiado-para-esta-quinta-1/). O CSV traz a data real.
4. Diferenças pequenas de prêmio na Tribuna PR (ex.: 2017, 306,0 contra 306,7 milhões) parecem arredondamento; foram usados os valores em centavos do NSC.

## Mega da Virada 2026 (ainda não sorteada)

| Item | Informação | Fonte |
|---|---|---|
| Concurso | 3100 | InfoMoney, CNN, Correio |
| Sorteio | 01/01/2027, 11h (Brasília), Espaço da Sorte, São Paulo | InfoMoney, CNN, Correio |
| Prazo | 22h de 31/12/2026; cotas de bolão digital até 9h de 01/01/2027 | InfoMoney, CNN |
| Prêmio estimado | R$ 1 bilhão ou mais | InfoMoney, CNN, Correio |
| Aposta simples | R$ 6 | InfoMoney, CNN, Correio |
| Chances (6 números) | sena 1 em 50.063.860; quina 1 em 154.518; quadra 1 em 2.332 (conferido por cálculo combinatório) | InfoMoney |
| Rateio | 90% sena, 5% quina, 5% quadra; não acumula | InfoMoney, Correio |

- InfoMoney: https://infomoney.com.br/consumo/mega-da-virada-2026-12-perguntas-e-respostas-sobre-o-premio
- CNN: https://www.cnnbrasil.com.br/economia/seu-bolso/loterias/mega-da-virada-2026-sorteia-maior-premio-da-historia-em-uma-semana-veja-como-apostar/
- Correio: https://www.correio24horas.com.br/brasil/com-premio-de-r-1-bilhao-caixa-emite-nota-com-orientacoes-para-a-mega-da-virada-1126

**O que mudou:** a data saiu da noite de 31/12 para a manhã de 01/01, para ampliar as vendas e evitar a instabilidade do ano anterior (https://www.correiobraziliense.com.br/brasil/2026/12/amp/7557088-caixa-mudou-o-dia-e-o-horario-do-sorteio-da-mega-da-virada.html). O formato segue 6 dezenas entre 60. O rateio de 90% para a sena (antes 62%) vale desde 2025, segundo o InfoMoney.

**Divergência de horário:** o BNLData informou 10h (https://bnldata.com.br/?p=189260). InfoMoney, CNN, Folha PE, Correio e Correio Braziliense informam 11h, valor adotado.

## Mais sorteados em toda a Mega-Sena (até o concurso 3099, 15/12/2026)

10 (365), 53 (352), 05 (337), 37 (336), 27 (334), 33 (333), 30 (332), 17 e 38 (331), 43 (329).
Fonte: https://www.lance.com.br/sites-de-apostas/numeros-mais-sorteados-mega-sena.html (fonte única). A base G, até o concurso 2797, também traz 10 (328) e 53 (319) no topo. O Olhar Digital publicou contagens bem menores (43 com 197), incompatíveis com a base G, e foi descartado.

## Não confirmado

- As páginas da Caixa não puderam ser acessadas (API bloqueada no ambiente, PDF com erro). Todas as fontes são secundárias e provavelmente derivam dos dados da Caixa.
- As datas exatas de 2009 a 2024 (31/12) vêm por extenso só do Só Matemática; a Band confirma a de 2024.
- O valor de R$ 37.025.110,94 de 2008 aparece em NSC, Band (arredondado) e BNLData; o Megaloterias mostra R$ 35 milhões, igual à estimativa divulgada na véspera.
