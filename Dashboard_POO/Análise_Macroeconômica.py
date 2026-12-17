# Command: streamlit run /Users/ejgmg/Documents/Python/Installing_Jupyter/Dashboard_POO/Análise_MacroeconômicaPOO.py
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st


class MacroDataProcessor:
    """Responsável por carregar, converter moedas e filtrar os dados macroeconômicos."""

    PAISES = ["USA", "UK", "Japan", "Portugal"]
    COLUNAS = [
        "year",
        "country",
        "gdp",
        "rgdpbarro",
        "rconsbarro",
        "iy",
        "unemp",
        "exports",
        "imports",
        "expliq",
        "crisisJST",
    ]
    MULTIPLICADOR = {
        "UK": 1.0,
        "Japan": 10.0**3,
        "Portugal": 10.0**-3,
    }

    def __init__(self, filepath: str):
        self.filepath = filepath

    def baixar(self) -> pd.DataFrame:
        return pd.read_excel(self.filepath)

    def process(self, dados_brutos: pd.DataFrame) -> pd.DataFrame:
        data = dados_brutos.copy()
        data["expliq"] = data["exports"] - data["imports"]

        for country, scale in self.MULTIPLICADOR.items():
            mask = data["country"] == country
            data.loc[mask, "gdp"] = (data.loc[mask, "gdp"] * scale) / data.loc[mask, "xrusd"]
            data.loc[mask, "expliq"] = (data.loc[mask, "expliq"] * scale) / data.loc[mask, "xrusd"]

        return data.loc[
            data["country"].isin(self.PAISES),
            self.COLUNAS,
        ].copy()


class CrisisTrajectoryAnalyzer:

    METRICS = ["rgdpbarro", "rconsbarro", "iy", "gdp", "unemp", "expliq"]
    PLOT_SPECS = [
        (
            "rgdpbarro_chg",
            "Efeito sobre o PIB per capita",
            "Variação % acumulada vs. t-1",
        ),
        (
            "rconsbarro_chg",
            "Efeito sobre o Consumo",
            "Variação % acumulada vs. t-1",
        ),
        (
            "iy_chg",
            "Efeito sobre o Investimento",
            "Variação vs. t-1 (p.p.)",
        ),
        (
            "gdp_chg",
            "Efeito sobre o PIB nominal",
            "Variação % acumulada vs. t-1",
        ),
        (
            "unemp_chg",
            "Efeito sobre o desemprego",
            "Variação vs. t-1 (p.p.)",
        ),
        (
            "expliq_chg",
            "Efeitos sobre a Exportação Líquida",
            "Diferença vs. t-1 (nível)",
        ),
    ]

    def __init__(self, moddata: pd.DataFrame):
        self.df = moddata.copy()
        self.df["year"] = pd.to_numeric(self.df["year"], errors="coerce")
        self.df = self.df.dropna(subset=["country", "year"]).sort_values(["country", "year"])

        for col in self.METRICS + ["crisisJST"]:
            self.df[col] = pd.to_numeric(self.df[col], errors="coerce")

    def filtrar_escopo(self, escopo: str) -> pd.DataFrame:
        mapa_paises = {
            "Estados Unidos (USA)": "USA",
            "Reino Unido (UK)": "UK",
            "Japão (Japan)": "Japan",
            "Portugal": "Portugal",
        }
        if escopo in mapa_paises:
            return self.df.loc[self.df["country"] == mapa_paises[escopo]].copy()
        return self.df.copy()  

    def montar_eventos(self, esc_df: pd.DataFrame) -> pd.DataFrame:
        eventos = esc_df.loc[esc_df["crisisJST"] > 0, ["country", "year"]].rename(
            columns={"year": "crisis_year"}
        )
        eventos = eventos.assign(event_id=lambda x: np.arange(len(x)))

        evento_df = esc_df.merge(eventos, on="country", how="inner")
        evento_df["h"] = evento_df["year"] - evento_df["crisis_year"]
        evento_df = evento_df.loc[evento_df["h"].between(-1, 5)].copy()

        if evento_df.empty:
            return evento_df

        baselines = (
            evento_df.loc[evento_df["h"] == -1, ["event_id"] + self.METRICS]
            .set_index("event_id")
            .rename(columns={c: f"{c}_base" for c in self.METRICS})
        )
        evento_df = evento_df.join(baselines, on="event_id")

        for col in ["rgdpbarro", "rconsbarro", "gdp"]:
            base = evento_df[f"{col}_base"]
            valido = base.notna() & (base != 0) & evento_df[col].notna()
            evento_df[f"{col}_chg"] = np.where(
                valido, 100.0 * (evento_df[col] - base) / base, np.nan
            )

        iy_valido = evento_df["iy"].notna() & evento_df["iy_base"].notna()
        evento_df["iy_chg"] = np.where(
            iy_valido, 100.0 * (evento_df["iy"] - evento_df["iy_base"]), np.nan
        )

        unemp_valido = evento_df["unemp"].notna() & evento_df["unemp_base"].notna()
        evento_df["unemp_chg"] = np.where(
            unemp_valido, evento_df["unemp"] - evento_df["unemp_base"], np.nan
        )

        expliq_valido = evento_df["expliq"].notna() & evento_df["expliq_base"].notna()
        evento_df["expliq_chg"] = np.where(
            expliq_valido, evento_df["expliq"] - evento_df["expliq_base"], np.nan
        )

        return evento_df

    def plot_trajectories(self, evento_df: pd.DataFrame) -> plt.Figure:
        fig, axes = plt.subplots(3, 2, figsize=(12, 11), sharex=True)
        axes = axes.flatten()

        for ax, (chg_col, title, ylabel) in zip(axes, self.PLOT_SPECS):
            grp = evento_df.groupby("h")[chg_col]
            stats = grp.agg(
                mean="mean",
                median="median",
                std="std",
                count="count",
            ).reindex(range(-1, 6))

            stats["se"] = stats["std"] / np.sqrt(stats["count"].clip(lower=1))
            horizons = stats.index.to_numpy()

            ax.fill_between(
                horizons,
                stats["mean"] - stats["se"],
                stats["mean"] + stats["se"],
                alpha=0.2,
                label="±1 SE",
            )
            ax.plot(horizons, stats["mean"], marker="o", linewidth=2, label="Média")
            ax.plot(
                horizons,
                stats["median"],
                marker="s",
                linestyle="--",
                linewidth=1.5,
                label="Mediana",
            )
            ax.axhline(0, color="black", linestyle=":", linewidth=1)
            ax.axvline(0, color="gray", linestyle="--", linewidth=0.9, alpha=0.7)

            ax.set_title(title)
            ax.set_ylabel(ylabel)
            ax.set_xticks(range(-1, 6))
            ax.set_xticklabels([f"t{h:+d}" if h != 0 else "t0" for h in range(-1, 6)])
            ax.grid(True, alpha=0.25)

        axes[0].legend(loc="best")
        for ax in axes[4:]:
            ax.set_xlabel("Anos relativos à crise (t0 = ano da crise)")

        fig.suptitle(
            "Trajetórias Pós-Crise em Relação ao Ano Pré-Crise (t-1)",
            fontsize=14,
            y=0.98,
        )
        plt.tight_layout()
        return fig


class MacroDashboardApp:
    """Controla a renderização do dashboard no Streamlit."""

    REFERENCE_URL = (
        "https://www.macrohistory.net/app/download/9834512469/JSTdatasetR6.dta?t=1720600177"
    )
    NOTABLE_RESULTS_TEXT = """Resultados Notáveis:
A componente de investimento (iy) sofre quedas mais prolongadas do que o consumo real per capita (rconsbarro).
PIB real per capita:
A banda de ±1 SE mantém-se relativamente estreita, confirmando uma trajectória mais contida e homogénea do PIB real per capita.

**Consumo real per capita**:  
Em comparação com o investimento, o consumo real per capita mostra maior estabilidade direccional ao longo de toda a janela.

**Investimento**:  
É a variável com recuo mais persistente em pontos percentuais, ilustrando o adiamento prolongado do investimento após crises.  

**PIB nominal**:  
A diferença crescente entre média e mediana aponta para assimetria à direita e episódios com forte expansão nominal no médio prazo.  

**Desemprego**:  
Sobe de forma marcada após o choque, atingindo o pico médio por volta de t+3 (cerca de 5,3 pp, com a mediana a rondar 4,2 pp–4,3 pp entre t+3 e t+4) e aliviando parcialmente em t+5 (média perto de 4,4 pp e mediana abaixo de 3 pp).

**Exportações Líquidas**:  
A mediana permanece praticamente junto a 0 ao longo de todo o horizonte, enquanto a média apresenta um salto expressivo em t+2 (acima de 12 unidades, com banda de ±1 SE a atingir quase 30) e mantém-se positiva até t+5 (cerca de 8 unidades).
Esse contraste forte entre média e mediana evidencia que poucos episódios com grandes variações positivas puxam a média para cima."""

    def __init__(self, filepath: str = "JSTdatasetR6.xlsx"):
        self.processor = MacroDataProcessor(filepath)

    def configure_page(self) -> None:
        st.set_page_config(
            page_title="Trabalho Final",
            page_icon=":bar_chart:",
            layout="wide",
        )

    def intro_e_dados_brutos(self, dados_brutos: pd.DataFrame) -> None:
        st.title("Análise Macroeconômica")
        st.write(
            """    Nesse trabalho, foi analisado o comportamento macroeconômico dos países **Estados Unidos, Reino Unido, Japão e Portugal** frente a crises economicas no século XX.
    Para essa análise foi utilizado o dataset macrofinanceiro desenvolvido por estudiosos da Universidade de Chicago disponível abaixo."""
        )
        st.write(dados_brutos)
        st.link_button(
            "Referência",
            self.REFERENCE_URL,
            icon_position="right",
        )

    def processamento(self, moddata: pd.DataFrame) -> None:
        st.subheader("Processamento de dados")
        st.write(
            """Dessa tabela inicial, foi isolado as linhas que se referem aos países examinados e as seguintes colunas:\n    
- year: Indica o ano ao qual se refere as linhas de dados.  
- country: Indica o país ao qual se refere os dados da linha.  
- gdp: PIB nominal do país em bilhões de dólares (USD).  
- rgdpbarro: PIB real per capita em bilhões de dólares (USD).  
- rconsbarro: Consumo real per capita em bilhões de dólares (USD).  
- iy: porcentagem do investimento com relação ao PIB.  
- unemp: desemprego.  
- exports: exportações em bilhões de dólares (USD).  
- imports: importações em bilhões de dólares (USD).  
- expliq: coluna criada para facilitar análise. Consiste em exportações - importações em bilhoes de dólares (USD).  
- crisisJST: 0-1 dummy que registra os anos que teve crise financeira sistemica."""
        )
        st.write(moddata)

    def resultados(self, moddata: pd.DataFrame) -> None:
        st.subheader("Resultados Gerais")
        st.write(
            "Média, mediana e faixa de ±1 erro padrão (SE) nos anos relativos ao início da crise (t0 = ano da crise)."
        )

        analyzer = CrisisTrajectoryAnalyzer(moddata)
        escopo = st.radio(
    "Escopo das crises:",
    [
        "Estados Unidos (USA)",
        "Reino Unido (UK)",
        "Japão (Japan)",
        "Portugal",
        "Todos os países",
    ],
    horizontal=True,
    key="escopo_trajetoria_media",
)
        esc_df = analyzer.filtrar_escopo(escopo)
        evento_df = analyzer.montar_eventos(esc_df)

        if evento_df.empty:
            st.warning("Não há eventos de crise suficientes para montar a trajetória.")
        else:
            fig = analyzer.plot_trajectories(evento_df)
            st.pyplot(fig)
            plt.close(fig)

        st.write(self.NOTABLE_RESULTS_TEXT)

    def run(self) -> None:
        self.configure_page()
        dados_brutos = self.processor.baixar()
        self.intro_e_dados_brutos(dados_brutos)

        moddata = self.processor.process(dados_brutos)
        self.processamento(moddata)
        self.resultados(moddata)


processor = MacroDataProcessor("JSTdatasetR6.xlsx")
moddata = processor.process(processor.baixar())

if __name__ == "__main__":
  app = MacroDashboardApp("JSTdatasetR6.xlsx")
  app.run()
