import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from Análise_MacroeconômicaPOO import moddata


class AnalisadorCrisesPais:
    """Prepara os dados de um país e gera os gráficos de crises e indicadores."""

    INDICADORES_PAINEL = [
        {
            "coluna": "iy",
            "titulo": "Efeito sobre o Investimento",
            "ylabel": "Investimento",
            "com_legenda": True,
            "linha_zero": False,
        },
        {
            "coluna": "unemp",
            "titulo": "Efeito sobre o desemprego",
            "ylabel": "Desemprego",
            "com_legenda": False,
            "linha_zero": False,
        },
        {
            "coluna": "expliq",
            "titulo": "Efeitos sobre a Exportação Líquida",
            "ylabel": "Exportação Líquida",
            "com_legenda": False,
            "linha_zero": True,
        },
        {
            "coluna": "rconsbarro",
            "titulo": "Efeitos sobre o Consumo",
            "ylabel": "Consumo",
            "com_legenda": False,
            "linha_zero": False,
        },
        {
            "coluna": "gdp",
            "titulo": "Efeitos sobre o PIB nominal",
            "ylabel": "PIB nominal",
            "com_legenda": False,
            "linha_zero": False,
        },
        {
            "coluna": "rgdpbarro",
            "titulo": "Efeito sobre o PIB per capita",
            "ylabel": "PIB per capita",
            "com_legenda": False,
            "linha_zero": False,
        },
    ]

    def __init__(self, dados: pd.DataFrame, codigo_pais: str = "UK"):
        self.codigo_pais = codigo_pais
        self.pais_df = dados.loc[dados["country"] == codigo_pais].copy()

    def listar_crises(self) -> list:
        crises_df = self.pais_df.loc[self.pais_df["crisisJST"] > 0, ["year"]]
        return pd.unique(crises_df["year"]).tolist()

    def plotar_pib_crises(self, titulo_grafico: str = "PIB Reino Unido") -> plt.Figure:
        crises = self.pais_df.loc[self.pais_df["crisisJST"] > 0]

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.set_title(titulo_grafico)
        ax.plot(self.pais_df["year"], self.pais_df["gdp"])
        ax.scatter(
            crises["year"], crises["gdp"], color="red", zorder=5, label="crise"
        )
        ax.set_xlabel("Ano")
        ax.set_ylabel("PIB")
        ax.legend()
        fig.tight_layout()
        return fig

    def plotar_sem_dados(self, titulo: str) -> plt.Figure:
        fig, ax = plt.subplots(figsize=(8, 4.5))
        ax.set_title(titulo)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.text(
            0.5,
            0.5,
            "Dados Insuficientes",
            ha="center",
            va="center",
            fontsize=12,
            color="#666666",
            transform=ax.transAxes,
        )
        fig.tight_layout()
        return fig

    def janela_crise(self, ano_crise: int) -> tuple[pd.DataFrame, pd.DataFrame]:
        anos = self.pais_df.loc[
            (self.pais_df["year"] >= ano_crise - 2)
            & (self.pais_df["year"] < ano_crise + 5)
        ]
        ponto_crise = anos.loc[anos["year"] == ano_crise]
        return anos, ponto_crise

    def plotar_indicador(
        self,
        anos: pd.DataFrame,
        ponto_crise: pd.DataFrame,
        coluna: str,
        titulo: str,
        ylabel: str,
        com_legenda: bool = False,
        linha_zero: bool = False,
    ) -> plt.Figure:
        dados_validos = anos.loc[anos[coluna].notna(), ["year", coluna]]
        if len(dados_validos) < 2:
            return self.plotar_sem_dados(titulo)

        fig, ax = plt.subplots(figsize=(8, 4.5))
        ax.set_title(titulo)
        ax.plot(anos["year"], anos[coluna], marker="o")
        ax.scatter(
            ponto_crise["year"],
            ponto_crise[coluna],
            color="red",
            zorder=5,
            label="ano da crise",
        )
        if linha_zero:
            ax.axhline(0, color="gray", linestyle="--", linewidth=1)
        ax.set_xlabel("Ano")
        ax.set_ylabel(ylabel)
        if com_legenda:
            ax.legend()
        fig.tight_layout()
        return fig


class PaginaPaisDashboard:
    """Renderiza a página de análise de crises do país no Streamlit."""

    COMENTARIOS_CRISE = {
        1890: "Na análise conjunta, o episódio de 1890 no Reino Unido assemelha-se mais a uma desaceleração cíclica com subida gradual do desemprego e ajuste moderado do produto (1892–1893) após um choque financeiro contido (a crise de Baring, célebre também pela contenção do pânico sem colapso sistémico total) do que a crises como a de 1893 ou 1930 nos EUA.",
        1974: "Na análise conjunta, o episódio de 1974 retrata uma dinâmica típica de estagflação / abrandamento com inflação: o PIB nominal não cai (ao contrário de 1929–1933 ou 1873–1875), mas o investimento contrai por vários anos (1974–1977), o desemprego sobe progressivamente até 1977, o consumo e o PIB per capita perdem ritmo na metade da década e a exportação líquida sofre um forte défice em 1974 antes de melhorar gradualmente até 1978",
        1991: "Na análise conjunta, 1991 apresenta um padrão de recuperação em dois tempos: consumo, PIB nominal e PIB per capita retomam a partir de 1992–1993, mas o desemprego só atinge o pico em 1993 e o investimento continua a recuar até 1995, evidenciando um ajustamento lento do crédito e do capital após o choque financeiro.",
        2007: "Na análise conjunta, o choque de 2007 no Reino Unido destaca-se por uma recuperação pós-crise mais anémica e arrastada do que a dos EUA no mesmo período: enquanto os EUA já exibem recuperação visível no consumo, no PIB nominal e no início da queda do desemprego até 2011, o Reino Unido termina a janela (2011) com o consumo no ponto mais baixo, o investimento estagnado no fundo do poço, o desemprego ainda em trajetória ascendente e o PIB nominal bem abaixo do nível de 2007.",
    }

    def __init__(
        self,
        analisador: AnalisadorCrisesPais,
        titulo_pagina: str = "Reino Unido",
        nome_pais_texto: str = "Reino Unido",
        titulo_grafico_pib: str = "PIB Reino Unido",
        selectbox_key: str = "selectbox_crise_uk",
    ):
        self.analisador = analisador
        self.titulo_pagina = titulo_pagina
        self.nome_pais_texto = nome_pais_texto
        self.titulo_grafico_pib = titulo_grafico_pib
        self.selectbox_key = selectbox_key

    def render_cabecalho_e_pib(self) -> None:
        st.title(self.titulo_pagina)
        st.write(
            f"Seguem os dados da tabela referentes exclusivamente ao {self.nome_pais_texto}."
        )
        st.write(self.analisador.pais_df)

        st.write(
            "Abaixo podemos ver o crescimento do PIB com relação ao tempo sobreposto aos períodos de crise."
        )
        fig = self.analisador.plotar_pib_crises(self.titulo_grafico_pib)
        st.pyplot(fig)
        plt.close(fig)

    def render_secao_crise_a_crise(self) -> None:
        st.subheader("Crise a crise")
        st.write(
            "Nessa seção vamos analisar os impactos das crises nos principais indicadores macroecoômicos"
        )

        crise = st.selectbox(
            "Escolha a crise:",
            self.analisador.listar_crises(),
            index=0,
            placeholder="Selecione...",
            key=self.selectbox_key,
        )

        anos, ponto_crise = self.analisador.janela_crise(crise)
        col1, col2 = st.columns(2)
        colunas_ui = [col1, col2]

        for idx, spec in enumerate(self.analisador.INDICADORES_PAINEL):
            with colunas_ui[idx % 2]:
                fig = self.analisador.plotar_indicador(
                    anos=anos,
                    ponto_crise=ponto_crise,
                    coluna=spec["coluna"],
                    titulo=spec["titulo"],
                    ylabel=spec["ylabel"],
                    com_legenda=spec["com_legenda"],
                    linha_zero=spec["linha_zero"],
                )
                st.pyplot(fig)
                plt.close(fig)

        comentario = self.COMENTARIOS_CRISE.get(crise)
        if comentario:
            st.write(comentario)

    def run(self) -> None:
        self.render_cabecalho_e_pib()
        self.render_secao_crise_a_crise()


analisador_uk = AnalisadorCrisesPais(moddata, codigo_pais="UK")
pagina_uk = PaginaPaisDashboard(
    analisador=analisador_uk,
    titulo_pagina="Reino Unido",
    nome_pais_texto="Reino Unido",
    titulo_grafico_pib="PIB Reino Unido",
    selectbox_key="selectbox_crise_uk",
)
pagina_uk.run()
