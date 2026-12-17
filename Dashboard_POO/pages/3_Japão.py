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

    def __init__(self, dados: pd.DataFrame, codigo_pais: str = "Japan"):
        self.codigo_pais = codigo_pais
        self.pais_df = dados.loc[dados["country"] == codigo_pais].copy()

    def listar_crises(self) -> list:
        crises_df = self.pais_df.loc[self.pais_df["crisisJST"] > 0, ["year"]]
        return pd.unique(crises_df["year"]).tolist()

    def plotar_pib_crises(self, titulo_grafico: str = "PIB Japão") -> plt.Figure:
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
        1871: "O PIB per capita é o único indicador com série anual ininterrupta de 1870 a 1875, com o ponto vermelho assinalado em 1871 (~3,28). Ao contrário das crises industriais e financeiras maduras (como EUA 1893, 1907, 1930 ou 2007), o indicador não mostra uma queda brusca no ano da crise nem nos anos imediatamente seguintes: cresce de forma lenta e linear entre 1870 (~3,26) e 1874 (~3,35) e dá um salto acentuado em 1875 (~3,59)",
        1890: "Na análise conjunta, este episódio de 1890 distingue-se por um recalibramento rápido do setor externo e do investimento no início da década de 1890 (com a exportação líquida a virar para positivo já em 1891–1892 e o investimento a atingir o fundo em 1892 antes de subir até 1894), ao mesmo tempo que o PIB nominal apresenta uma correção mais prolongada entre 1890 e 1893 antes de recuperar em 1894",
        1901: "Este episódio de 1901 combina um PIB nominal em trajetória ascendente com fragilidades reais e externas após o choque: o investimento leva vários anos para tocar o fundo (1904) antes de disparar em 1905, enquanto o PIB per capita sofre um tombo imediato em 1902 e o consumo e a exportação líquida fecham a janela em 1905 em patamares inferiores aos do início do período",
        1907: "Comparando os dois painéis de 1907, enquanto nos EUA o choque financeiro provocou uma contração imediata e concentrada em 1908 (no PIB, no consumo, no investimento e no emprego), nesta economia o impacto real foi mais suave e desfasado: o consumo não caiu, o produto apenas perdeu tração entre 1908 e 1910, e a contração do investimento e o ajuste positivo da exportação líquida ocorreram um ano mais tarde, em 1909.",
        1920: "O episódio de 1920 evidencia uma dissociação marcante entre consumo e investimento/setor externo: enquanto o PIB per capita sofre um choque curto em 1920 e o consumo retoma imediatamente uma trajetória ascendente, o investimento entra numa contração plurianual até 1923, o PIB nominal enfrenta pressões deflacionárias e a exportação líquida aprofunda o défice ao longo do início da década de 1920.",
        1927: "O episódio de 1927 no Japão ilustra um duplo choque encadeado: o pânico bancário de 1927 foi inicialmente amortecido em 1928–1929 (mantendo o produto, o consumo e o investimento em níveis relativamente firmes), mas a fragilidade financeira remanescente combinada com a deflação e a crise internacional de 1930–1931 provocou um colapso severo no investimento e uma contração pronunciada do PIB nominal, do PIB per capita e do consumo no final da janela.",
        1997: 'O episódio de 1997 no Japão destaca-se pelo padrão de recessão de balanços com ajustamento lento e deflacionário: ao contrário de crises agudas em "V" (como EUA 1907), não há um colapso único e rápido, mas sim uma erosão contínua do investimento e subida persistente do desemprego até 2001, enquanto o superavit comercial em 1998–1999 funciona como principal válvula de escape externa.',
    }

    def __init__(
        self,
        analisador: AnalisadorCrisesPais,
        titulo_pagina: str = "Japão",
        nome_pais_texto: str = "Japão",
        titulo_grafico_pib: str = "PIB Japão",
        selectbox_key: str = "selectbox_crise_jap",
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


analisador_jap = AnalisadorCrisesPais(moddata, codigo_pais="Japan")
pagina_jap = PaginaPaisDashboard(
    analisador=analisador_jap,
    titulo_pagina="Japão",
    nome_pais_texto="Japão",
    titulo_grafico_pib="PIB Japão",
    selectbox_key="selectbox_crise_jap",
)
pagina_jap.run()
