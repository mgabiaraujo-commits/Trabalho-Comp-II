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

    def __init__(self, dados: pd.DataFrame, codigo_pais: str = "Portugal"):
        self.codigo_pais = codigo_pais
        self.pais_df = dados.loc[dados["country"] == codigo_pais].copy()

    def listar_crises(self) -> list:
        crises_df = self.pais_df.loc[self.pais_df["crisisJST"] > 0, ["year"]]
        return pd.unique(crises_df["year"]).tolist()

    def plotar_pib_crises(self, titulo_grafico: str = "PIB Portugal") -> plt.Figure:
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
        1890: "Assim como o caso do Japão em 1871, o episódio de Portugal em 1890 combina restrição de séries históricas (sem dados de investimento, desemprego ou consumo) com uma trajetória de contração/instabilidade do produto no início da década de 1890 — em particular a queda do PIB nominal até 1892 e a instabilidade do PIB per capita até 1894 —, enquanto o défice externo se reduz temporariamente entre 1890 e 1892 antes de voltar a oscilar.",
        1920: "Este episódio de 1920 destaca-se pelo forte recuo do PIB nominal em 1920–1921 acompanhado de expansão do consumo e do PIB per capita até 1923 e défice externo contínuo, sem séries disponíveis de investimento ou desemprego para complementar a leitura interna",
        1923: "Este episódio de 1923 mostra uma recuperação mais forte na segunda metade da janela (1925–1927) — com salto do PIB nominal a partir de 1925, crescimento do consumo e pico do PIB per capita em 1927 —, mas contrasta com o alargamento do défice na exportação líquida até 1927 e com a ausência de séries de investimento e desemprego.",
        1931: "Este episódio de 1931 mostra um contraste claro em relação ao colapso prolongado de 1929–1933 nos EUA: o PIB nominal atinge o fundo em 1932 e recupera até 1934, o consumo e o PIB per capita avançam de forma marcante até 1934 (com recuo em 1935), e a exportação líquida alivia em 1931–1932 antes de voltar a deteriorar-se até 1935, embora sem dados de investimento e desemprego para avaliar o quadro completo.",
        2008: "Este episódio de 2008 destaca-se por um agravamento tardio e cumulativo na segunda metade da janela (2010–2012): após uma oscilação inicial em 2008–2010, o investimento, o consumo, o PIB nominal e o PIB per capita deterioram-se de forma sincronizada até 2012, o desemprego escala além de 15% e a redução do défice externo reflete o aperto e a contração da atividade doméstica",
    }

    def __init__(
        self,
        analisador: AnalisadorCrisesPais,
        titulo_pagina: str = "Portugal",
        nome_pais_texto: str = "Portugal",
        titulo_grafico_pib: str = "PIB Portugal",
        selectbox_key: str = "selectbox_crise_port",
    ):
        self.analisador = analisador
        self.titulo_pagina = titulo_pagina
        self.nome_pais_texto = nome_pais_texto
        self.titulo_grafico_pib = titulo_grafico_pib
        self.selectbox_key = selectbox_key

    def render_cabecalho_e_pib(self) -> None:
        st.title(self.titulo_pagina)
        st.write(
            f"Seguem os dados da tabela referentes exclusivamente a {self.nome_pais_texto}."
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


analisador_port = AnalisadorCrisesPais(moddata, codigo_pais="Portugal")
pagina_port = PaginaPaisDashboard(
    analisador=analisador_port,
    titulo_pagina="Portugal",
    nome_pais_texto="Portugal",
    titulo_grafico_pib="PIB Portugal",
    selectbox_key="selectbox_crise_port",
)
pagina_port.run()
