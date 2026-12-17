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

    def __init__(self, dados: pd.DataFrame, codigo_pais: str = "USA"):
        self.pais_df = dados.loc[dados["country"] == codigo_pais].copy()

    def listar_crises(self) -> list:
        crises_df = self.pais_df.loc[self.pais_df["crisisJST"] > 0, ["year"]]
        return pd.unique(crises_df["year"]).tolist()

    def plotar_pib_crises(self) -> plt.Figure:
        crises = self.pais_df.loc[self.pais_df["crisisJST"] > 0]

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.set_title("PIB EUA")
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
        1873: "O painel mostra um padrão clássico de choque financeiro seguido de ajuste real: 1873 marca o ponto de virada (com pico no PIB nominal e no PIB per capita e início de enfraquecimento do investimento), 1874–1875 concentram o aperto/contração (queda do investimento, recuo do PIB nominal e estagnação do consumo, enquanto a exportação líquida melhora) e 1876–1877 sinalizam recuperação gradual na maioria das séries.",
        1893: "No conjunto, o painel retrata uma crise muito mais severa na atividade real e no emprego do que a de 1873: o choque financeiro começa a derrubar o investimento, o produto e a disparar o desemprego já em 1893, mas o fundo da recessão concentra-se em 1894 (vale do consumo, do PIB nominal e do PIB per capita, e pico do desemprego), seguido por uma recuperação irregular marcada por uma nova desaceleração em 1896 antes da retomada mais firme em 1897.",
        1907: 'No conjunto, o Pânico de 1907 caracteriza-se como uma crise aguda, porém de curta duração (em formato de "V"): como o colapso financeiro ocorreu no outono de 1907, os piores efeitos reais concentram-se em 1908 (vale do investimento, consumo, PIB nominal e PIB per capita, e pico do desemprego), mas já em 1909 todos os indicadores mostram forte recuperação.',
        1930: "O ponto central da análise conjunta é que 1930 se destaca pela sincronia negativa entre demanda interna e setor externo: sem o amortecedor das exportações líquidas e com o investimento próximo de zero, a contração de emprego, consumo e PIB torna-se muito mais profunda e duradoura do que nos pânicos financeiros anteriores.",
        1984: "Na análise conjunta, 1984 contrasta fortemente com as crises financeiras sistémicas mais antigas da amostra: trata-se de um episódio financeiro contido no seio de uma fase de expansão real e queda do desemprego, onde o principal desequilíbrio visível nos gráficos está no aprofundamento do défice comercial (exportação líquida) e no arrefecimento tardio do investimento na segunda metade da década.",
        2007: "Na análise conjunta de toda a série, a crise de 2007 situa-se num ponto intermédio severo entre os choques curtos de balanço (como 1907) e a catástrofe sistémica e deflacionária de 1930: há uma contração relevante do investimento, do consumo e do PIB per capita até 2009–2010 e um desemprego que demora a ceder, mas com recuperação mais rápida do PIB nominal e menor destruição do comércio global do que na Grande Depressão.",
    }

    def __init__(self, analisador: AnalisadorCrisesPais):
        self.analisador = analisador

    def render_cabecalho_e_pib(self) -> None:
        st.title("Estados Unidos")
        st.write(
            "Seguem os dados da tabela referentes exclusivamente aos Estados Unidos."
        )
        st.write(self.analisador.pais_df)

        st.write(
            "Abaixo podemos ver o crescimento do PIB com relação ao tempo sobreposto aos períodos de crise."
        )
        fig = self.analisador.plotar_pib_crises()
        st.pyplot(fig)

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
            key="selectbox_crise_usa",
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


analisador_usa = AnalisadorCrisesPais(moddata, codigo_pais="USA")
pagina_usa = PaginaPaisDashboard(analisador_usa)
pagina_usa.run()
