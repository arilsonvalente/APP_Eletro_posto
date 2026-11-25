"""
Módulo de Geração de Gráficos do Banco de Dados MySQL (eletrobel_posto).
Gera painéis visuais (Matplotlib + CustomTkinter) com gráficos de:
1. Potência instalada (kW) por Estação de Recarga
2. Tarifa (R$/kWh) por Estação vs. Média da Rede
3. Distribuição de Status e Padrões de Conectores
4. Capacidade de Bateria (kWh) da Frota de Veículos & Preços de Serviços
"""
import os
import customtkinter as ctk
from tkinter import messagebox
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import database
from analise import gerar_analise_banco

# Cores do tema escuro EletroBel
COLOR_BG = "#0A0E14"
COLOR_CARD_BG = "#131922"
COLOR_CARD_BORDER = "#1F2B37"
COLOR_ACCENT = "#00E676"
COLOR_ACCENT_HOVER = "#00C853"
COLOR_BLUE = "#38BDF8"
COLOR_WARN = "#FFA500"
COLOR_ROSE = "#FB7185"
COLOR_TEXT_MAIN = "#FFFFFF"
COLOR_TEXT_MUTED = "#8A99AD"

CAMINHO_IMAGEM_PADRAO = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "painel_graficos_banco.png",
)


def _estilizar_eixo(ax, titulo: str):
    """Aplica o estilo visual escuro EletroBel a um eixo Matplotlib."""
    ax.set_facecolor(COLOR_CARD_BG)
    ax.set_title(titulo, color=COLOR_TEXT_MAIN, fontsize=11, fontweight="bold", pad=10)
    ax.tick_params(colors=COLOR_TEXT_MUTED, labelsize=8.5)
    for spine in ax.spines.values():
        spine.set_color(COLOR_CARD_BORDER)
    ax.grid(True, linestyle="--", alpha=0.18, color="#8A99AD")
    ax.set_axisbelow(True)


def _desenhar_grafico_potencia(ax, dados: dict):
    """Gráfico 1: Potência (kW) por Estação de Recarga."""
    _estilizar_eixo(ax, "Potência por Estação de Recarga (kW)")
    estacoes = sorted(
        dados["estacoes"]["lista"],
        key=lambda x: float(x.get("potencia_kw") or 0),
    )
    nomes = [e["nome"].replace("Estação ", "").replace("Shopping ", "") for e in estacoes]
    valores = [float(e.get("potencia_kw") or 0) for e in estacoes]
    cores = [COLOR_ACCENT if v >= 100 else (COLOR_BLUE if v >= 50 else COLOR_WARN) for v in valores]

    barras = ax.barh(nomes, valores, color=cores, height=0.58, edgecolor="#0A0E14")
    ax.set_xlabel("Potência (kW)", color=COLOR_TEXT_MUTED, fontsize=9)
    max_val = max(valores) if valores else 150
    ax.set_xlim(0, max_val * 1.22)

    for barra, val in zip(barras, valores):
        ax.text(
            val + (max_val * 0.02),
            barra.get_y() + barra.get_height() / 2,
            f"{val:.0f} kW",
            va="center",
            ha="left",
            color=COLOR_TEXT_MAIN,
            fontsize=8.5,
            fontweight="bold",
        )


def _desenhar_grafico_tarifas(ax, dados: dict):
    """Gráfico 2: Comparativo de Tarifas (R$/kWh) por Estação."""
    _estilizar_eixo(ax, "Tarifa por Estação (R$/kWh) vs. Média")
    estacoes = dados["estacoes"]["lista"]
    nomes = [e["nome"].replace("Estação ", "").replace("Shopping ", "")[:16] for e in estacoes]
    precos = [float(e.get("preco_kwh") or 0) for e in estacoes]
    media = dados["estacoes"]["preco_medio_kwh"]

    cores = [COLOR_ACCENT if p <= media else COLOR_BLUE for p in precos]
    barras = ax.bar(range(len(nomes)), precos, color=cores, width=0.55)
    ax.set_xticks(range(len(nomes)))
    ax.set_xticklabels(nomes, rotation=22, ha="right", fontsize=8)
    ax.set_ylabel("R$ / kWh", color=COLOR_TEXT_MUTED, fontsize=9)
    max_p = max(precos) if precos else 2.5
    ax.set_ylim(0, max_p * 1.28)

    if media > 0:
        ax.axhline(media, color=COLOR_WARN, linestyle="--", linewidth=1.4, label=f"Média: R$ {media:.2f}")
        ax.legend(facecolor=COLOR_BG, edgecolor=COLOR_CARD_BORDER, labelcolor=COLOR_TEXT_MAIN, fontsize=8)

    for barra, val in zip(barras, precos):
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            val + 0.05,
            f"R${val:.2f}",
            ha="center",
            va="bottom",
            color=COLOR_TEXT_MAIN,
            fontsize=8,
            fontweight="bold",
        )


def _desenhar_grafico_conectores_status(ax, dados: dict):
    """Gráfico 3: Distribuição por Tipo de Conector e Status."""
    _estilizar_eixo(ax, "Distribuição por Tipo de Conector & Status")
    por_conector = dados["estacoes"]["por_conector"]
    por_status = dados["estacoes"]["por_status"]

    labels = list(por_conector.keys()) + [f"Status: {k}" for k in por_status.keys()]
    valores = list(por_conector.values()) + list(por_status.values())
    paleta = [COLOR_BLUE, COLOR_ACCENT, "#A78BFA", "#22C55E", COLOR_WARN, COLOR_ROSE]
    cores = [paleta[i % len(paleta)] for i in range(len(labels))]

    wedges, texts, autotexts = ax.pie(
        valores,
        labels=labels,
        autopct="%1.0f%%",
        startangle=135,
        colors=cores,
        pctdistance=0.75,
        wedgeprops={"width": 0.45, "edgecolor": COLOR_CARD_BG, "linewidth": 2},
        textprops={"color": COLOR_TEXT_MAIN, "fontsize": 8.5},
    )
    for at in autotexts:
        at.set_color("#0A0E14")
        at.set_fontweight("bold")
        at.set_fontsize(8)
    ax.grid(False)


def _desenhar_grafico_veiculos_servicos(ax, dados: dict):
    """Gráfico 4: Capacidade de Bateria (kWh) dos Veículos e Preços de Serviços."""
    _estilizar_eixo(ax, "Bateria da Frota (kWh) & Serviços (R$/10)")
    veiculos = dados["veiculos"]["lista"]
    servicos = dados["servicos"]["lista"]

    categorias = []
    valores = []
    rotulos = []
    cores = []

    for v in veiculos:
        nome_v = f"{v.get('marca', '').upper()} {v.get('modelo', '').title()}"
        cap = float(v.get("capacidade_bateria_kwh") or 0)
        categorias.append(nome_v)
        valores.append(cap)
        rotulos.append(f"{cap:.0f} kWh")
        cores.append(COLOR_BLUE)

    for s in servicos:
        nome_s = s.get("titulo", "Serviço")[:18]
        preco = float(s.get("preco") or 0)
        # Escala normalizada (/10) para visualização conjunta com rótulo em R$ reais
        val_esc = preco / 10.0
        categorias.append(nome_s)
        valores.append(val_esc)
        rotulos.append(f"R$ {preco:.0f}")
        cores.append(COLOR_ACCENT)

    barras = ax.barh(categorias, valores, color=cores, height=0.55)
    max_v = max(valores) if valores else 100
    ax.set_xlim(0, max_v * 1.26)
    ax.set_xlabel("Escala Comparativa (Azul: Bateria kWh | Verde: Serviço R$÷10)", color=COLOR_TEXT_MUTED, fontsize=8)

    for barra, rot, val in zip(barras, rotulos, valores):
        ax.text(
            val + (max_v * 0.02),
            barra.get_y() + barra.get_height() / 2,
            rot,
            va="center",
            ha="left",
            color=COLOR_TEXT_MAIN,
            fontsize=8.5,
            fontweight="bold",
        )


def criar_figura_dashboard(dados: dict = None, modo: str = "Painel Completo (4 Gráficos)") -> Figure:
    """Cria e retorna a Figure Matplotlib de acordo com o modo selecionado."""
    if dados is None:
        dados = gerar_analise_banco()

    fig = Figure(figsize=(11.2, 6.2), dpi=100, facecolor=COLOR_BG)

    if modo == "Potência por Estação (kW)":
        ax = fig.add_subplot(111)
        _desenhar_grafico_potencia(ax, dados)
        fig.subplots_adjust(left=0.22, right=0.95, top=0.90, bottom=0.12)
    elif modo == "Tarifas por Estação (R$/kWh)":
        ax = fig.add_subplot(111)
        _desenhar_grafico_tarifas(ax, dados)
        fig.subplots_adjust(left=0.10, right=0.95, top=0.90, bottom=0.22)
    elif modo == "Status & Conectores":
        ax = fig.add_subplot(111)
        _desenhar_grafico_conectores_status(ax, dados)
        fig.subplots_adjust(left=0.08, right=0.92, top=0.90, bottom=0.08)
    elif modo == "Frota de Veículos & Serviços":
        ax = fig.add_subplot(111)
        _desenhar_grafico_veiculos_servicos(ax, dados)
        fig.subplots_adjust(left=0.22, right=0.95, top=0.90, bottom=0.12)
    else:
        ax1 = fig.add_subplot(221)
        ax2 = fig.add_subplot(222)
        ax3 = fig.add_subplot(223)
        ax4 = fig.add_subplot(224)

        _desenhar_grafico_potencia(ax1, dados)
        _desenhar_grafico_tarifas(ax2, dados)
        _desenhar_grafico_conectores_status(ax3, dados)
        _desenhar_grafico_veiculos_servicos(ax4, dados)
        fig.subplots_adjust(left=0.17, right=0.96, top=0.92, bottom=0.13, wspace=0.34, hspace=0.45)

    return fig


def gerar_imagem_graficos(caminho_saida: str = CAMINHO_IMAGEM_PADRAO) -> str:
    """Renderiza o painel completo de gráficos do banco MySQL e salva como PNG."""
    dados = gerar_analise_banco()
    fig = criar_figura_dashboard(dados, modo="Painel Completo (4 Gráficos)")
    fig.savefig(caminho_saida, dpi=140, facecolor=COLOR_BG)
    return caminho_saida


class GraficoBancoApp(ctk.CTkFrame):
    """Interface gráfica CustomTkinter com o Dashboard de Gráficos do Banco MySQL."""

    def __init__(self, master, abrir_menu_callback=None, abrir_analise_callback=None):
        for widget in master.winfo_children():
            widget.destroy()

        super().__init__(master, fg_color=COLOR_BG)
        self.pack(fill="both", expand=True)

        self.master = master
        self.abrir_menu_callback = abrir_menu_callback
        self.abrir_analise_callback = abrir_analise_callback
        self.canvas_mpl = None
        self.modo_atual = "Painel Completo (4 Gráficos)"

        self.master.title("EletroBel - Gráficos e Indicadores do Banco de Dados MySQL")
        self.construir_interface()

    def voltar_menu(self):
        if self.abrir_menu_callback:
            self.abrir_menu_callback()
        else:
            try:
                from menu import Menu
                Menu(self.master)
            except Exception:
                self.master.destroy()

    def abrir_tela_analise(self):
        if self.abrir_analise_callback:
            self.abrir_analise_callback()
        else:
            try:
                from analise import AnaliseBancoApp
                AnaliseBancoApp(self.master, self.abrir_menu_callback, lambda: GraficoBancoApp(self.master, self.abrir_menu_callback))
            except Exception as e:
                print(f"Erro ao abrir análise: {e}")

    def exportar_png(self):
        try:
            caminho = gerar_imagem_graficos()
            messagebox.showinfo(
                "Gráficos Exportados",
                f"Painel de gráficos salvo com sucesso em:\n{caminho}",
            )
        except Exception as e:
            messagebox.showerror("Erro ao Exportar", f"Não foi possível salvar a imagem: {e}")

    def alterar_modo(self, novo_modo: str):
        self.modo_atual = novo_modo
        self.renderizar_grafico()

    def construir_interface(self):
        for widget in self.winfo_children():
            widget.destroy()

        # Cabeçalho
        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.pack(fill="x", padx=28, pady=(18, 10))

        title_frame = ctk.CTkFrame(top_bar, fg_color="transparent")
        title_frame.pack(side="left")

        ctk.CTkLabel(
            title_frame,
            text="📊 Dashboard de Gráficos — Banco de Dados MySQL",
            font=ctk.CTkFont(size=21, weight="bold"),
            text_color=COLOR_TEXT_MAIN,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame,
            text="Visualização em tempo real das tabelas usuarios, estacoes, veiculos, recargas e servicos",
            font=ctk.CTkFont(size=11),
            text_color=COLOR_TEXT_MUTED,
        ).pack(anchor="w")

        actions = ctk.CTkFrame(top_bar, fg_color="transparent")
        actions.pack(side="right")

        self.combo_modo = ctk.CTkComboBox(
            actions,
            values=[
                "Painel Completo (4 Gráficos)",
                "Potência por Estação (kW)",
                "Tarifas por Estação (R$/kWh)",
                "Status & Conectores",
                "Frota de Veículos & Serviços",
            ],
            command=self.alterar_modo,
            width=225,
            height=34,
            fg_color=COLOR_CARD_BG,
            button_color=COLOR_ACCENT,
            button_hover_color=COLOR_ACCENT_HOVER,
            border_color=COLOR_CARD_BORDER,
        )
        self.combo_modo.set(self.modo_atual)
        self.combo_modo.pack(side="left", padx=6)

        ctk.CTkButton(
            actions,
            text="📈 Relatório de Análise",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=COLOR_ACCENT,
            hover_color=COLOR_ACCENT_HOVER,
            text_color="#000000",
            height=34,
            width=165,
            command=self.abrir_tela_analise,
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="💾 Salvar PNG",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#182436",
            hover_color="#22324A",
            text_color=COLOR_BLUE,
            border_width=1,
            border_color=COLOR_CARD_BORDER,
            height=34,
            width=115,
            command=self.exportar_png,
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="← Menu",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="transparent",
            hover_color="#18222F",
            text_color=COLOR_TEXT_MAIN,
            border_width=1,
            border_color=COLOR_CARD_BORDER,
            height=34,
            width=95,
            command=self.voltar_menu,
        ).pack(side="left", padx=(5, 0))

        # Container do gráfico Matplotlib
        self.chart_container = ctk.CTkFrame(
            self,
            fg_color=COLOR_CARD_BG,
            border_width=1,
            border_color=COLOR_CARD_BORDER,
            corner_radius=14,
        )
        self.chart_container.pack(fill="both", expand=True, padx=28, pady=(0, 20))

        self.renderizar_grafico()

    def renderizar_grafico(self):
        for widget in self.chart_container.winfo_children():
            widget.destroy()

        dados = gerar_analise_banco()
        fig = criar_figura_dashboard(dados, modo=self.modo_atual)

        self.canvas_mpl = FigureCanvasTkAgg(fig, master=self.chart_container)
        self.canvas_mpl.draw()
        widget_mpl = self.canvas_mpl.get_tk_widget()
        widget_mpl.configure(bg=COLOR_BG, highlightthickness=0)
        widget_mpl.pack(fill="both", expand=True, padx=10, pady=10)


if __name__ == "__main__":
    database.inicializar_banco()
    caminho_png = gerar_imagem_graficos()
    print(f"[OK] Painel de gráficos exportado em: {caminho_png}")

    app = ctk.CTk()
    app.geometry("1180x740")
    app.minsize(980, 640)
    GraficoBancoApp(app)
    app.mainloop()
