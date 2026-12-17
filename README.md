# Análise Macroeconômica Comparativa de Crises Históricas (Computação II)

Projeto desenvolvido para a disciplina de **Computação II**, focado no processamento, visualização e interpretação comparativa de séries macroeconômicas históricas ao redor de episódios de crise financeira e econômica.

## Visão Geral

O programa permite inspecionar janelas temporais (de `t - 2` a `t + 4`, destacando o **ano da crise** em vermelho) para seis dimensões macroeconômicas:
* **Investimento**
* **Desemprego** (exibindo *"Dados Insuficientes"* quando a série histórica não possui cobertura confiável na janela)
* **Exportação Líquida**
* **Consumo**
* **PIB nominal**
* **PIB per capita**

A base de referência segue a estrutura de painel histórico (`year`, `country`, `iso`, `ifs`) no estilo da **Jordà–Schularick–Taylor (JST) Macrohistory Database**, contendo variáveis reais, nominais, externas, monetárias, de crédito, fiscais e de retorno de ativos[cite: 172].

## Episódios e Painéis Analisados no Trabalho

Entre os casos explorados na análise comparativa estão:
* **Estados Unidos:** 1873, 1893, 1907, 1930 (Grande Depressão), 1984 e 2007 (Grande Recessão)[cite: 172, 173, 174, 175, 176, 177].
* **Reino Unido:** 1890 e 2007[cite: 178, 181].
* **Japão:** 1871 (Era Meiji)[cite: 182].
* **Portugal:** 1890[cite: 189].
* **Outras janelas/episódios de crise da série:** 1890, 1901, 1907, 1920 (duas séries/janelas), 1923, 1927 (Japão), 1931, 1974, 1991 e 2008[cite: 179, 180, 183, 184, 185, 186, 187, 188, 190, 191, 192, 193].

## Principais Padrões Observados na Análise Conjunta

* **Colapso prolongado e sem válvula externa:** Em **EUA 1930**, observa-se contração sincronizada de investimento, consumo, emprego e PIB, agravada pela queda da exportação líquida e pela deflação[cite: 175].
* **Choques agudos em "V" ou com recuperação mais rápida:** Em **EUA 1907**, o impacto real concentra-se em 1908 com retomada já em 1909[cite: 174].
* **Recuperações lentas ou desfasadas:** Em episódios como **EUA 2007**, **Reino Unido 2007**, **1974**, **1991**, **Japão 1997** e **2008**, o desemprego e/ou o investimento apresentam trajetórias prolongadas de ajuste ou recuperação incompleta dentro da janela de sete anos[cite: 177, 179, 180, 181, 188, 193].
* **Episódios de expansão ou desequilíbrio setorial:** Em **EUA 1984**, o produto, o consumo e o emprego avançam na janela, enquanto o foco negativo recai sobre o aprofundamento do déficit na exportação líquida e o recuo tardio do investimento[cite: 176].
* **Limitações históricas de dados:** Em crises mais antigas ou em séries com cobertura parcial (como **Japão 1871** ou **Portugal 1890**), vários indicadores aparecem como *"Dados Insuficientes"*, exigindo cautela na comparação direta com períodos recentes[cite: 182, 189].
