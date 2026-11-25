"""
Módulo de Análise Estatística e Operacional do Banco de Dados MySQL (eletrobel_posto).
Gera indicadores (KPIs), diagnósticos de infraestrutura de recarga, análise de frota
de veículos elétricos, usuários e serviços, tanto em relatório textual quanto em
interface gráfica CustomTkinter.
"""
from collections import Counter
from datetime import datetime
import customtkinter as ctk
import database

# Paleta de cores EletroBel
COLOR_BG = "#0A0E14"
COLOR_CARD_BG = "#131922"
COLOR_CARD_BORDER = "#1F2B37"
COLOR_ACCENT = "#00E676"
COLOR_ACCENT_HOVER = "#00C853"
COLOR_BLUE = "#38BDF8"
COLOR_WARN = "#FFA500"
COLOR_DANGER = "#FF5252"
COLOR_TEXT_MAIN = "#FFFFFF"
COLOR_TEXT_MUTED = "#8A99AD"


def gerar_analise_banco() -> dict:
    """
    Consulta todas as tabelas do banco de dados MySQL (`eletrobel_posto`) e retorna
    um dicionário completo com métricas, distribuições, rankings e insights.
    """
    ok_conn, info_conn = database.verificar_conexao()
    usuarios = database.listar_usuarios()
    estacoes = database.listar_estacoes()
    veiculos = database.listar_veiculos()
    recargas = database.listar_recargas()
    servicos = database.listar_servicos()

    # 1. Análise de Usuários
    total_usuarios = len(usuarios)
    tipos_usuarios = Counter(u.get("tipo", "cliente") for u in usuarios)
    total_admins = tipos_usuarios.get("admin", 0)
    total_clientes = tipos_usuarios.get("cliente", 0)

    # 2. Análise de Estações de Recarga
    total_estacoes = len(estacoes)
    potencias = [float(e.get("potencia_kw") or 0.0) for e in estacoes]
    precos_kwh = [float(e.get("preco_kwh") or 0.0) for e in estacoes if e.get("preco_kwh") is not None]

    potencia_total_kw = sum(potencias)
    potencia_media_kw = (potencia_total_kw / total_estacoes) if total_estacoes else 0.0
    potencia_max_kw = max(potencias) if potencias else 0.0
    potencia_min_kw = min(potencias) if potencias else 0.0

    preco_medio_kwh = (sum(precos_kwh) / len(precos_kwh)) if precos_kwh else 0.0
    preco_min_kwh = min(precos_kwh) if precos_kwh else 0.0
    preco_max_kwh = max(precos_kwh) if precos_kwh else 0.0

    status_estacoes = Counter(e.get("status", "Disponível") for e in estacoes)
    qtd_disponiveis = status_estacoes.get("Disponível", 0)
    qtd_ocupadas = status_estacoes.get("Ocupado", 0)
    qtd_manutencao = status_estacoes.get("Manutenção", 0)
    taxa_disponibilidade = ((qtd_disponiveis / total_estacoes) * 100.0) if total_estacoes else 0.0

    estacoes_dc_rapida = [e for e in estacoes if float(e.get("potencia_kw") or 0.0) >= 50.0]
    estacoes_ac_normal = [e for e in estacoes if float(e.get("potencia_kw") or 0.0) < 50.0]

    cidades_estacoes = Counter(
        "Ananindeua" if "ananindeua" in (e.get("endereco", "") + " " + e.get("nome", "")).lower() else "Belém"
        for e in estacoes
    )

    conectores_counter = Counter()
    for e in estacoes:
        raw_con = e.get("tipo_conector") or "Não informado"
        for parte in raw_con.split("/"):
            c_limpo = parte.strip()
            if c_limpo:
                conectores_counter[c_limpo] += 1

    estacao_mais_potente = max(estacoes, key=lambda x: float(x.get("potencia_kw") or 0.0)) if estacoes else None
    estacao_mais_economica = min(estacoes, key=lambda x: float(x.get("preco_kwh") or 999.0)) if estacoes else None

    # 3. Análise de Veículos Elétricos
    total_veiculos = len(veiculos)
    baterias = [float(v.get("capacidade_bateria_kwh") or 0.0) for v in veiculos if v.get("capacidade_bateria_kwh")]
    capacidade_total_baterias = sum(baterias)
    capacidade_media_bateria = (capacidade_total_baterias / len(baterias)) if baterias else 0.0
    marcas_veiculos = Counter((v.get("marca") or "Outros").upper() for v in veiculos)

    # 4. Análise de Recargas
    total_recargas = len(recargas)
    energia_total_kwh = sum(float(r.get("energia_kwh") or 0.0) for r in recargas)
    receita_recargas = sum(float(r.get("valor_total") or 0.0) for r in recargas)

    # Estimativa potencial de recarga completa (0 a 80%) da frota cadastrada na tarifa média
    energia_potencial_frota_80 = capacidade_total_baterias * 0.80
    receita_potencial_ciclo_frota = energia_potencial_frota_80 * preco_medio_kwh

    # 5. Análise de Serviços
    total_servicos = len(servicos)
    precos_servicos = [float(s.get("preco") or 0.0) for s in servicos]
    valor_catalogo_servicos = sum(precos_servicos)
    ticket_medio_servicos = (valor_catalogo_servicos / total_servicos) if total_servicos else 0.0

    # 6. Geração de Insights Automáticos
    insights = [
        f"Disponibilidade da Rede: {taxa_disponibilidade:.1f}% das estações ({qtd_disponiveis} de {total_estacoes}) estão prontas para uso imediato.",
        f"Capacidade de Carga Rápida: {len(estacoes_dc_rapida)} de {total_estacoes} estações ({(len(estacoes_dc_rapida)/total_estacoes*100 if total_estacoes else 0):.0f}%) operam em corrente contínua (DC ≥ 50 kW), somando {potencia_total_kw:.0f} kW instalados.",
        f"Tarifa Competitiva: O preço médio na rede é de R$ {preco_medio_kwh:.2f}/kWh (variando entre R$ {preco_min_kwh:.2f}/kWh e R$ {preco_max_kwh:.2f}/kWh).",
    ]
    if estacao_mais_potente:
        insights.append(
            f"Destaque de Alta Potência: '{estacao_mais_potente['nome']}' lidera com {float(estacao_mais_potente['potencia_kw']):.0f} kW ({estacao_mais_potente['tipo_conector']})."
        )
    if estacao_mais_economica:
        insights.append(
            f"Melhor Custo-Benefício: '{estacao_mais_economica['nome']}' oferece a menor tarifa a R$ {float(estacao_mais_economica['preco_kwh']):.2f}/kWh."
        )
    if total_veiculos > 0:
        tempo_medio_min = ((capacidade_media_bateria * 0.8) / potencia_media_kw * 60.0) if potencia_media_kw else 0.0
        insights.append(
            f"Frota de Veículos: {total_veiculos} veículo(s) elétrico(s) cadastrado(s) com bateria média de {capacidade_media_bateria:.1f} kWh (tempo médio estimado de ~{tempo_medio_min:.0f} min para carga de 0 a 80% na potência média da rede)."
        )

    return {
        "data_geracao": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "conexao_ok": ok_conn,
        "conexao_info": info_conn,
        "usuarios": {
            "total": total_usuarios,
            "admins": total_admins,
            "clientes": total_clientes,
            "lista": usuarios,
        },
        "estacoes": {
            "total": total_estacoes,
            "disponiveis": qtd_disponiveis,
            "ocupadas": qtd_ocupadas,
            "manutencao": qtd_manutencao,
            "taxa_disponibilidade": taxa_disponibilidade,
            "potencia_total_kw": potencia_total_kw,
            "potencia_media_kw": potencia_media_kw,
            "potencia_max_kw": potencia_max_kw,
            "potencia_min_kw": potencia_min_kw,
            "preco_medio_kwh": preco_medio_kwh,
            "preco_min_kwh": preco_min_kwh,
            "preco_max_kwh": preco_max_kwh,
            "dc_rapida_qtd": len(estacoes_dc_rapida),
            "ac_normal_qtd": len(estacoes_ac_normal),
            "por_cidade": dict(cidades_estacoes),
            "por_conector": dict(conectores_counter),
            "por_status": dict(status_estacoes),
            "mais_potente": estacao_mais_potente,
            "mais_economica": estacao_mais_economica,
            "lista": estacoes,
        },
        "veiculos": {
            "total": total_veiculos,
            "capacidade_total_kwh": capacidade_total_baterias,
            "capacidade_media_kwh": capacidade_media_bateria,
            "por_marca": dict(marcas_veiculos),
            "lista": veiculos,
        },
        "recargas": {
            "total": total_recargas,
            "energia_total_kwh": energia_total_kwh,
            "receita_total": receita_recargas,
            "energia_potencial_frota_80": energia_potencial_frota_80,
            "receita_potencial_ciclo_frota": receita_potencial_ciclo_frota,
            "lista": recargas,
        },
        "servicos": {
            "total": total_servicos,
            "valor_total_catalogo": valor_catalogo_servicos,
            "ticket_medio": ticket_medio_servicos,
            "lista": servicos,
        },
        "insights": insights,
    }


def gerar_relatorio_texto(dados: dict = None) -> str:
    """Formata a análise completa do banco de dados em texto estruturado."""
    if dados is None:
        dados = gerar_analise_banco()

    est = dados["estacoes"]
    usr = dados["usuarios"]
    veic = dados["veiculos"]
    rec = dados["recargas"]
    srv = dados["servicos"]

    linhas = [
        "=" * 78,
        "   RELATÓRIO DE ANÁLISE DO BANCO DE DADOS MYSQL - ELETROBEL POSTO",
        "=" * 78,
        f"Data/Hora da Análise : {dados['data_geracao']}",
        f"Status da Conexão    : {dados['conexao_info']}",
        "-" * 78,
        "1. RESUMO EXECUTIVO DE TABELAS (MySQL: eletrobel_posto)",
        f"   • Usuários Cadastrados  : {usr['total']} ({usr['clientes']} clientes | {usr['admins']} administradores)",
        f"   • Estações de Recarga   : {est['total']} ({est['disponiveis']} disponíveis | {est['ocupadas']} ocupadas | {est['manutencao']} manutenção)",
        f"   • Veículos Elétricos    : {veic['total']} (Capacidade somada: {veic['capacidade_total_kwh']:.1f} kWh | Média: {veic['capacidade_media_kwh']:.1f} kWh)",
        f"   • Histórico de Recargas : {rec['total']} sessões ({rec['energia_total_kwh']:.2f} kWh | R$ {rec['receita_total']:.2f})",
        f"   • Catálogo de Serviços  : {srv['total']} serviços (Ticket médio: R$ {srv['ticket_medio']:.2f})",
        "-" * 78,
        "2. INDICADORES TÉCNICOS E TARIFÁRIOS DA REDE DE ELETROPOSTOS",
        f"   • Potência Total Instalada : {est['potencia_total_kw']:.1f} kW (Média: {est['potencia_media_kw']:.1f} kW/estação)",
        f"   • Faixa de Potência        : {est['potencia_min_kw']:.1f} kW até {est['potencia_max_kw']:.1f} kW",
        f"   • Perfil de Carregamento   : {est['dc_rapida_qtd']} Carga Rápida (DC >= 50kW) | {est['ac_normal_qtd']} Carga AC (< 50kW)",
        f"   • Tarifa Média do kWh      : R$ {est['preco_medio_kwh']:.2f}/kWh (Mín: R$ {est['preco_min_kwh']:.2f} | Máx: R$ {est['preco_max_kwh']:.2f})",
        f"   • Distribuição por Cidade  : " + ", ".join(f"{c}: {q}" for c, q in est["por_cidade"].items()),
        f"   • Padrões de Conectores    : " + ", ".join(f"{c}: {q}x" for c, q in est["por_conector"].items()),
        "-" * 78,
        "3. PRINCIPAIS INSIGHTS E DIAGNÓSTICOS",
    ]
    for idx, ins in enumerate(dados["insights"], 1):
        linhas.append(f"   [{idx}] {ins}")
    linhas.append("=" * 78)
    return "\n".join(linhas)


class AnaliseBancoApp(ctk.CTkFrame):
    """Interface gráfica CustomTkinter para exibição da Análise do Banco de Dados MySQL."""

    def __init__(self, master, abrir_menu_callback=None, abrir_graficos_callback=None):
        for widget in master.winfo_children():
            widget.destroy()

        super().__init__(master, fg_color=COLOR_BG)
        self.pack(fill="both", expand=True)

        self.master = master
        self.abrir_menu_callback = abrir_menu_callback
        self.abrir_graficos_callback = abrir_graficos_callback

        self.master.title("EletroBel - Análise Estatística do Banco de Dados MySQL")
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

    def abrir_tela_graficos(self):
        if self.abrir_graficos_callback:
            self.abrir_graficos_callback()
        else:
            try:
                from grafico import GraficoBancoApp
                GraficoBancoApp(self.master, self.abrir_menu_callback)
            except Exception as e:
                print(f"Erro ao abrir gráficos: {e}")

    def construir_interface(self):
        for widget in self.winfo_children():
            widget.destroy()

        dados = gerar_analise_banco()
        est = dados["estacoes"]
        usr = dados["usuarios"]
        veic = dados["veiculos"]
        srv = dados["servicos"]

        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color="#1F2D3D",
            scrollbar_button_hover_color=COLOR_ACCENT,
        )
        scroll.pack(fill="both", expand=True, padx=32, pady=20)

        # Barra de topo
        top_bar = ctk.CTkFrame(scroll, fg_color="transparent")
        top_bar.pack(fill="x", pady=(0, 16))

        title_box = ctk.CTkFrame(top_bar, fg_color="transparent")
        title_box.pack(side="left")

        ctk.CTkLabel(
            title_box,
            text="📈 Análise do Banco de Dados MySQL (eletrobel_posto)",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLOR_TEXT_MAIN,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_box,
            text=f"{dados['conexao_info']}  •  Atualizado em {dados['data_geracao']}",
            font=ctk.CTkFont(size=11),
            text_color=COLOR_ACCENT if dados["conexao_ok"] else COLOR_WARN,
        ).pack(anchor="w")

        btns_bar = ctk.CTkFrame(top_bar, fg_color="transparent")
        btns_bar.pack(side="right")

        ctk.CTkButton(
            btns_bar,
            text="📊 Ver Gráficos do Banco",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=COLOR_ACCENT,
            hover_color=COLOR_ACCENT_HOVER,
            text_color="#000000",
            height=34,
            width=180,
            command=self.abrir_tela_graficos,
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            btns_bar,
            text="🔄 Atualizar Análise",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#182436",
            hover_color="#22324A",
            text_color=COLOR_BLUE,
            border_width=1,
            border_color=COLOR_CARD_BORDER,
            height=34,
            width=150,
            command=self.construir_interface,
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            btns_bar,
            text="← Voltar ao Menu",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="transparent",
            hover_color="#18222F",
            text_color=COLOR_TEXT_MAIN,
            border_width=1,
            border_color=COLOR_CARD_BORDER,
            height=34,
            width=140,
            command=self.voltar_menu,
        ).pack(side="left", padx=(6, 0))

        # Linha 1: Cards de KPIs
        kpi_grid = ctk.CTkFrame(scroll, fg_color="transparent")
        kpi_grid.pack(fill="x", pady=(0, 18))
        for col in range(5):
            kpi_grid.grid_columnconfigure(col, weight=1, uniform="kpi")

        kpis = [
            ("⚡ Potência Instalada", f"{est['potencia_total_kw']:.0f} kW", f"Média: {est['potencia_media_kw']:.1f} kW/posto", COLOR_ACCENT),
            ("🔌 Eletropostos Ativos", f"{est['disponiveis']}/{est['total']}", f"{est['taxa_disponibilidade']:.0f}% Disponibilidade", COLOR_BLUE),
            ("💲 Tarifa Média kWh", f"R$ {est['preco_medio_kwh']:.2f}", f"Mín R$ {est['preco_min_kwh']:.2f} | Máx R$ {est['preco_max_kwh']:.2f}", COLOR_ACCENT),
            ("🚗 Frota Cadastrada", f"{veic['total']} Veículos", f"Bateria média: {veic['capacidade_media_kwh']:.1f} kWh", COLOR_BLUE),
            ("👥 Usuários & Serviços", f"{usr['total']} Usuários", f"{srv['total']} Serviços (Méd R$ {srv['ticket_medio']:.0f})", COLOR_WARN),
        ]

        for idx, (titulo, valor, sub, cor) in enumerate(kpis):
            card = ctk.CTkFrame(
                kpi_grid,
                fg_color=COLOR_CARD_BG,
                border_width=1,
                border_color=COLOR_CARD_BORDER,
                corner_radius=12,
            )
            card.grid(row=0, column=idx, sticky="nsew", padx=5, pady=4)

            ctk.CTkLabel(
                card,
                text=titulo,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=COLOR_TEXT_MUTED,
            ).pack(anchor="w", padx=14, pady=(12, 2))

            ctk.CTkLabel(
                card,
                text=valor,
                font=ctk.CTkFont(size=22, weight="bold"),
                text_color=cor,
            ).pack(anchor="w", padx=14, pady=(0, 2))

            ctk.CTkLabel(
                card,
                text=sub,
                font=ctk.CTkFont(size=10),
                text_color=COLOR_TEXT_MUTED,
            ).pack(anchor="w", padx=14, pady=(0, 12))

        # Linha 2: Diagnósticos & Insights Automáticos
        insights_card = ctk.CTkFrame(
            scroll,
            fg_color=COLOR_CARD_BG,
            border_width=1,
            border_color=COLOR_CARD_BORDER,
            corner_radius=12,
        )
        insights_card.pack(fill="x", pady=(0, 18))

        ctk.CTkLabel(
            insights_card,
            text="🧠 Diagnósticos e Insights Automáticos do Banco de Dados",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=COLOR_TEXT_MAIN,
        ).pack(anchor="w", padx=18, pady=(14, 8))

        for ins in dados["insights"]:
            row_i = ctk.CTkFrame(insights_card, fg_color="transparent")
            row_i.pack(fill="x", padx=18, pady=3)
            ctk.CTkLabel(
                row_i,
                text="✔",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=COLOR_ACCENT,
            ).pack(side="left", padx=(0, 8))
            ctk.CTkLabel(
                row_i,
                text=ins,
                font=ctk.CTkFont(size=12),
                text_color=COLOR_TEXT_MAIN,
                anchor="w",
                justify="left",
            ).pack(side="left", fill="x", expand=True)

        ctk.CTkFrame(insights_card, fg_color="transparent", height=10).pack()

        # Linha 3: Tabelas Analíticas Lado a Lado (Estações & Frota/Serviços)
        mid_grid = ctk.CTkFrame(scroll, fg_color="transparent")
        mid_grid.pack(fill="x", pady=(0, 18))
        mid_grid.grid_columnconfigure(0, weight=3)
        mid_grid.grid_columnconfigure(1, weight=2)

        # Coluna Esquerda: Ranking de Estações no MySQL
        est_card = ctk.CTkFrame(
            mid_grid,
            fg_color=COLOR_CARD_BG,
            border_width=1,
            border_color=COLOR_CARD_BORDER,
            corner_radius=12,
        )
        est_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ctk.CTkLabel(
            est_card,
            text="⚡ Análise Detalhada das Estações de Recarga (MySQL)",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLOR_TEXT_MAIN,
        ).pack(anchor="w", padx=16, pady=(14, 8))

        for e in sorted(est["lista"], key=lambda x: float(x.get("potencia_kw") or 0), reverse=True):
            item = ctk.CTkFrame(est_card, fg_color="#0E141C", corner_radius=8)
            item.pack(fill="x", padx=14, pady=4)

            top_e = ctk.CTkFrame(item, fg_color="transparent")
            top_e.pack(fill="x", padx=12, pady=(8, 2))

            ctk.CTkLabel(
                top_e,
                text=f"{e['nome']} ({e['tipo_conector']})",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLOR_TEXT_MAIN,
            ).pack(side="left")

            cor_st = COLOR_ACCENT if e.get("status") == "Disponível" else COLOR_WARN
            ctk.CTkLabel(
                top_e,
                text=f"● {e.get('status')}  |  {float(e['potencia_kw']):.0f} kW  |  R$ {float(e['preco_kwh']):.2f}/kWh",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=cor_st,
            ).pack(side="right")

            # Barra de proporção de potência
            pct_pot = min(1.0, float(e.get("potencia_kw") or 0) / max(1.0, est["potencia_max_kw"]))
            bar = ctk.CTkProgressBar(item, height=6, progress_color=COLOR_ACCENT, fg_color="#1E2B3C")
            bar.pack(fill="x", padx=12, pady=(2, 8))
            bar.set(pct_pot)

        ctk.CTkFrame(est_card, fg_color="transparent", height=8).pack()

        # Coluna Direita: Frota de Veículos, Conectores e Serviços
        dir_card = ctk.CTkFrame(
            mid_grid,
            fg_color=COLOR_CARD_BG,
            border_width=1,
            border_color=COLOR_CARD_BORDER,
            corner_radius=12,
        )
        dir_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ctk.CTkLabel(
            dir_card,
            text="🚗 Frota de Veículos & Catálogo de Serviços",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLOR_TEXT_MAIN,
        ).pack(anchor="w", padx=16, pady=(14, 8))

        for v in veic["lista"]:
            v_box = ctk.CTkFrame(dir_card, fg_color="#0E141C", corner_radius=8)
            v_box.pack(fill="x", padx=14, pady=4)
            ctk.CTkLabel(
                v_box,
                text=f"🚘 {v.get('marca', '').upper()} {v.get('modelo', '').title()} ({v.get('ano', '-')}) — Placa: {v.get('placa', '-')}",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLOR_BLUE,
            ).pack(anchor="w", padx=12, pady=(8, 2))
            ctk.CTkLabel(
                v_box,
                text=f"Bateria: {float(v.get('capacidade_bateria_kwh') or 0):.1f} kWh  |  Conector: {v.get('tipo_conector')}  |  Proprietário: {v.get('proprietario', 'Cliente')}",
                font=ctk.CTkFont(size=11),
                text_color=COLOR_TEXT_MUTED,
            ).pack(anchor="w", padx=12, pady=(0, 8))

        ctk.CTkLabel(
            dir_card,
            text="🛠️ Serviços Técnicos Cadastrados",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLOR_TEXT_MAIN,
        ).pack(anchor="w", padx=16, pady=(12, 4))

        for s in srv["lista"]:
            s_box = ctk.CTkFrame(dir_card, fg_color="#0E141C", corner_radius=8)
            s_box.pack(fill="x", padx=14, pady=3)
            ctk.CTkLabel(
                s_box,
                text=f"• {s.get('titulo')} — R$ {float(s.get('preco') or 0):.2f}",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=COLOR_ACCENT,
            ).pack(anchor="w", padx=12, pady=6)


if __name__ == "__main__":
    database.inicializar_banco()
    print(gerar_relatorio_texto())

    app = ctk.CTk()
    app.geometry("1180x740")
    app.minsize(980, 640)
    AnaliseBancoApp(app)
    app.mainloop()
