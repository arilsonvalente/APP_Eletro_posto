import json
import math
import os
import urllib.parse
import urllib.request
import webbrowser
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image
import database

# Paleta de cores EletroBel
COLOR_BG = "#0A0E14"
COLOR_CARD_BG = "#131922"
COLOR_CARD_BORDER = "#1F2B37"
COLOR_ACCENT = "#00E676"        # Verde neon elétrico
COLOR_ACCENT_HOVER = "#00C853"
COLOR_TEXT_MAIN = "#FFFFFF"
COLOR_TEXT_MUTED = "#8A99AD"
COLOR_INPUT_BG = "#182229"
COLOR_INPUT_BORDER = "#253440"


def PerfilUsuario(janela, usuario, abrir_menu, fazer_logout=None):
    """
    Renderiza a 'Pasta do Usuário' (Área do Cliente), apresentando todos os
    dados cadastrais, resumo de consumo, veículos cadastrados e histórico de recargas.
    """
    for widget in janela.winfo_children():
        widget.destroy()

    janela.title(f"EletroBel - Área do Cliente | {usuario.get('nome', 'Usuário')}")
    janela.geometry("1100x720")
    janela.minsize(980, 640)
    janela.configure(fg_color=COLOR_BG)

    # Função de logout padrão caso não seja fornecida
    def logout():
        if fazer_logout:
            fazer_logout()
        else:
            abrir_menu()

    # Container de rolagem principal
    scroll = ctk.CTkScrollableFrame(
        janela,
        fg_color="transparent",
        scrollbar_button_color="#1F2D3D",
        scrollbar_button_hover_color=COLOR_ACCENT
    )
    scroll.pack(fill="both", expand=True, padx=40, pady=25)

    # Atualiza informações do usuário do banco
    usuario_id = usuario.get("id")
    dados_atualizados = database.obter_usuario_por_id(usuario_id) if usuario_id else usuario
    if not dados_atualizados:
        dados_atualizados = usuario

    eh_admin = (
        str(dados_atualizados.get("tipo", "")).strip().lower() == "admin"
        or str(dados_atualizados.get("usuario", "")).strip().lower() == "admin"
    )
    titulo_area = "Área do Administrador" if eh_admin else "Área do Cliente"
    janela.title(f"EletroBel - {titulo_area} | {dados_atualizados.get('nome', 'Usuário')}")

    # ==========================================
    # BARRA SUPERIOR / CABEÇALHO DA CONTA
    # ==========================================
    top_bar = ctk.CTkFrame(scroll, fg_color="transparent")
    top_bar.pack(fill="x", pady=(0, 20))

    # Logo e identificação (LOGO_ELETROBEL_POSTO_NOVO.jpg)
    brand_frame = ctk.CTkFrame(top_bar, fg_color="transparent")
    brand_frame.pack(side="left")

    logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "LOGO_ELETROBEL_POSTO_NOVO.jpg")
    if os.path.exists(logo_path):
        try:
            pil_logo = Image.open(logo_path)
            altura_logo = 50
            largura_logo = int(altura_logo * (pil_logo.width / pil_logo.height))
            logo_ctk = ctk.CTkImage(
                light_image=pil_logo,
                dark_image=pil_logo,
                size=(largura_logo, altura_logo),
            )
            lbl_logo_img = ctk.CTkLabel(brand_frame, image=logo_ctk, text="")
            lbl_logo_img.image = logo_ctk
            lbl_logo_img.pack(side="left", padx=(0, 10))
        except Exception:
            pass

    ctk.CTkLabel(
        brand_frame,
        text="EletroBel",
        font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold"),
        text_color=COLOR_TEXT_MAIN
    ).pack(side="left")

    ctk.CTkLabel(
        brand_frame,
        text=f" | {titulo_area}",
        font=ctk.CTkFont(family="Segoe UI", size=16),
        text_color=COLOR_ACCENT if eh_admin else COLOR_TEXT_MUTED
    ).pack(side="left")

    def voltar_ao_perfil():
        PerfilUsuario(janela, dados_atualizados, abrir_menu, fazer_logout)

    def abrir_graficos_admin():
        from grafico import GraficoBancoApp
        GraficoBancoApp(janela, voltar_ao_perfil, abrir_analise_admin)

    def abrir_analise_admin():
        from analise import AnaliseBancoApp
        AnaliseBancoApp(janela, voltar_ao_perfil, abrir_graficos_admin)

    # Botões de navegação no topo
    actions_frame = ctk.CTkFrame(top_bar, fg_color="transparent")
    actions_frame.pack(side="right")

    ctk.CTkButton(
        actions_frame,
        text="📍 Postos Próximos",
        font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
        fg_color=COLOR_ACCENT,
        hover_color=COLOR_ACCENT_HOVER,
        text_color="#000000",
        corner_radius=8,
        height=34,
        command=lambda: abrir_modal_postos_proximos(janela, dados_atualizados)
    ).pack(side="left", padx=5)

    if eh_admin:
        ctk.CTkButton(
            actions_frame,
            text="📊 Gráficos",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=COLOR_ACCENT,
            hover_color=COLOR_ACCENT_HOVER,
            text_color="#000000",
            corner_radius=8,
            height=34,
            command=abrir_graficos_admin
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions_frame,
            text="📈 Análise do Banco",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color="#182436",
            hover_color="#22324A",
            text_color="#38BDF8",
            border_width=1,
            border_color=COLOR_CARD_BORDER,
            corner_radius=8,
            height=34,
            command=abrir_analise_admin
        ).pack(side="left", padx=5)

    ctk.CTkButton(
        actions_frame,
        text="🏠 Início / Postos",
        font=ctk.CTkFont(family="Segoe UI", size=13),
        fg_color="#18222F",
        hover_color="#223244",
        text_color=COLOR_TEXT_MAIN,
        corner_radius=8,
        height=34,
        command=abrir_menu
    ).pack(side="left", padx=5)

    ctk.CTkButton(
        actions_frame,
        text="🚪 Sair da Conta",
        font=ctk.CTkFont(family="Segoe UI", size=13),
        fg_color="transparent",
        hover_color="#331A1D",
        text_color="#FF6B6B",
        border_width=1,
        border_color="#552222",
        corner_radius=8,
        height=34,
        command=logout
    ).pack(side="left", padx=5)

    resumo = database.obter_resumo_usuario(usuario_id) if usuario_id else {
        "total_recargas": 0, "total_kwh": 0.0, "total_valor": 0.0, "total_veiculos": 0
    }

    # ==========================================
    # CARD DE BOAS-VINDAS / PERFIL PRINCIPAL
    # ==========================================
    hero_card = ctk.CTkFrame(
        scroll,
        fg_color=COLOR_CARD_BG,
        border_color=COLOR_CARD_BORDER,
        border_width=1.5,
        corner_radius=16
    )
    hero_card.pack(fill="x", pady=(0, 20), ipady=12)

    hero_content = ctk.CTkFrame(hero_card, fg_color="transparent")
    hero_content.pack(fill="x", padx=25, pady=10)

    # Avatar com ícone
    avatar_box = ctk.CTkFrame(
        hero_content,
        fg_color="#182A22",
        border_color=COLOR_ACCENT,
        border_width=1.5,
        width=60,
        height=60,
        corner_radius=30
    )
    avatar_box.pack(side="left", padx=(0, 20))
    avatar_box.pack_propagate(False)

    ctk.CTkLabel(
        avatar_box,
        text="👤",
        font=ctk.CTkFont(size=26)
    ).place(relx=0.5, rely=0.5, anchor="center")

    info_box = ctk.CTkFrame(hero_content, fg_color="transparent")
    info_box.pack(side="left", fill="both")

    nome_cliente = dados_atualizados.get("nome", "Cliente EletroBel")
    tipo_conta = dados_atualizados.get("tipo", "cliente").capitalize()
    membro_desde = str(dados_atualizados.get("criado_em", "Recente"))[:10]

    title_frame = ctk.CTkFrame(info_box, fg_color="transparent")
    title_frame.pack(anchor="w")

    ctk.CTkLabel(
        title_frame,
        text=nome_cliente,
        font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
        text_color=COLOR_TEXT_MAIN
    ).pack(side="left", padx=(0, 10))

    badge_tipo = ctk.CTkLabel(
        title_frame,
        text=f"● {tipo_conta}",
        font=ctk.CTkFont(size=12, weight="bold"),
        text_color=COLOR_ACCENT,
        fg_color="#0F2E20",
        corner_radius=12,
        padx=10,
        pady=2
    )
    badge_tipo.pack(side="left")

    ctk.CTkLabel(
        info_box,
        text=f"E-mail: {dados_atualizados.get('email', '-')}  |  Usuário: @{dados_atualizados.get('usuario', '-')}  |  Membro desde: {membro_desde}",
        font=ctk.CTkFont(family="Segoe UI", size=13),
        text_color=COLOR_TEXT_MUTED
    ).pack(anchor="w", pady=(4, 0))

    # Botão de Recomendação Inteligente por Localização no Card do Cliente
    ctk.CTkButton(
        hero_content,
        text="📍 Localizar Melhores Postos Próximos\n(Menor Preço • Distância • Disponibilidade)",
        font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
        fg_color=COLOR_ACCENT,
        hover_color=COLOR_ACCENT_HOVER,
        text_color="#000000",
        corner_radius=10,
        height=48,
        width=265,
        command=lambda: abrir_modal_postos_proximos(janela, dados_atualizados)
    ).pack(side="right", padx=(15, 0))

    # ==========================================
    # CARDS DE MÉTRICAS / ESTATÍSTICAS
    # ==========================================
    metrics_frame = ctk.CTkFrame(scroll, fg_color="transparent")
    metrics_frame.pack(fill="x", pady=(0, 25))
    metrics_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="metric")

    cards_metricas = [
        ("⚡", f"{resumo.get('total_recargas', 0)}", "Sessões de Recarga", COLOR_ACCENT),
        ("🔋", f"{resumo.get('total_kwh', 0.0):.1f} kWh", "Energia Consumida", "#40C4FF"),
        ("💳", f"R$ {resumo.get('total_valor', 0.0):.2f}", "Total Investido", "#FFD700"),
        ("🚗", f"{resumo.get('total_veiculos', 0)}", "Veículos Cadastrados", "#B388FF")
    ]

    for col, (icone, valor, rotulo, cor) in enumerate(cards_metricas):
        card_m = ctk.CTkFrame(
            metrics_frame,
            fg_color=COLOR_CARD_BG,
            border_color=COLOR_CARD_BORDER,
            border_width=1.5,
            corner_radius=14
        )
        card_m.grid(row=0, column=col, padx=6, pady=5, sticky="nsew", ipady=8)

        ctk.CTkLabel(card_m, text=icone, font=ctk.CTkFont(size=24)).pack(pady=(12, 2))
        ctk.CTkLabel(card_m, text=valor, font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"), text_color=cor).pack()
        ctk.CTkLabel(card_m, text=rotulo, font=ctk.CTkFont(size=12), text_color=COLOR_TEXT_MUTED).pack(pady=(0, 10))

    # ==========================================
    # SEÇÃO EXCLUSIVA DO ADMINISTRADOR: GRÁFICOS & ANÁLISE DO BANCO
    # ==========================================
    if eh_admin:
        admin_card = ctk.CTkFrame(
            scroll,
            fg_color=COLOR_CARD_BG,
            border_color=COLOR_ACCENT,
            border_width=1.5,
            corner_radius=14
        )
        admin_card.pack(fill="x", pady=(0, 22))

        admin_inner = ctk.CTkFrame(admin_card, fg_color="transparent")
        admin_inner.pack(fill="x", padx=22, pady=16)

        admin_txt = ctk.CTkFrame(admin_inner, fg_color="transparent")
        admin_txt.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            admin_txt,
            text="🛡️ Painel do Administrador — Inteligência & Banco de Dados MySQL",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLOR_ACCENT
        ).pack(anchor="w")

        ctk.CTkLabel(
            admin_txt,
            text="Acesse os gráficos em tempo real e o relatório estatístico completo do banco de dados eletrobel_posto.",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLOR_TEXT_MUTED
        ).pack(anchor="w", pady=(2, 0))

        admin_btns = ctk.CTkFrame(admin_inner, fg_color="transparent")
        admin_btns.pack(side="right")

        ctk.CTkButton(
            admin_btns,
            text="📊 Abrir Gráficos do Banco",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=COLOR_ACCENT,
            hover_color=COLOR_ACCENT_HOVER,
            text_color="#000000",
            corner_radius=8,
            height=38,
            width=200,
            command=abrir_graficos_admin
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            admin_btns,
            text="📈 Abrir Análise do Banco",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color="#182436",
            hover_color="#22324A",
            text_color="#38BDF8",
            border_width=1,
            border_color=COLOR_CARD_BORDER,
            corner_radius=8,
            height=38,
            width=200,
            command=abrir_analise_admin
        ).pack(side="left")

    # ==========================================
    # SEÇÃO: MEUS VEÍCULOS ELÉTRICOS
    # ==========================================
    veiculos_header = ctk.CTkFrame(scroll, fg_color="transparent")
    veiculos_header.pack(fill="x", pady=(10, 8))

    ctk.CTkLabel(
        veiculos_header,
        text="🚗 Meus Veículos Elétricos",
        font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
        text_color=COLOR_TEXT_MAIN
    ).pack(side="left")

    def recarregar_tela():
        PerfilUsuario(janela, dados_atualizados, abrir_menu, fazer_logout)

    btn_novo_veiculo = ctk.CTkButton(
        veiculos_header,
        text="+ Cadastrar Veículo",
        font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
        fg_color=COLOR_ACCENT,
        hover_color=COLOR_ACCENT_HOVER,
        text_color="#000000",
        corner_radius=8,
        height=32,
        command=lambda: abrir_modal_novo_veiculo(janela, usuario_id, recarregar_tela)
    )
    btn_novo_veiculo.pack(side="right")

    veiculos_container = ctk.CTkFrame(scroll, fg_color="transparent")
    veiculos_container.pack(fill="x", pady=(0, 25))

    lista_veiculos = database.listar_veiculos(usuario_id) if usuario_id else []

    if not lista_veiculos:
        vazio_frame = ctk.CTkFrame(
            veiculos_container,
            fg_color=COLOR_CARD_BG,
            border_color=COLOR_CARD_BORDER,
            border_width=1,
            corner_radius=12
        )
        vazio_frame.pack(fill="x", ipady=20)

        ctk.CTkLabel(
            vazio_frame,
            text="Você ainda não possui nenhum veículo elétrico cadastrado.",
            font=ctk.CTkFont(size=14),
            text_color=COLOR_TEXT_MUTED
        ).pack(pady=(8, 4))

        ctk.CTkLabel(
            vazio_frame,
            text="Cadastre seu carro elétrico para obter estimativas de tempo e registrar recargas facilmente.",
            font=ctk.CTkFont(size=12),
            text_color=COLOR_TEXT_MUTED
        ).pack(pady=(0, 10))
    else:
        veiculos_container.grid_columnconfigure((0, 1), weight=1, uniform="veic")
        for idx, veic in enumerate(lista_veiculos):
            r = idx // 2
            c = idx % 2
            card_v = ctk.CTkFrame(
                veiculos_container,
                fg_color=COLOR_CARD_BG,
                border_color=COLOR_CARD_BORDER,
                border_width=1.5,
                corner_radius=14
            )
            card_v.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")

            box_v = ctk.CTkFrame(card_v, fg_color="transparent")
            box_v.pack(fill="both", expand=True, padx=16, pady=14)

            header_v = ctk.CTkFrame(box_v, fg_color="transparent")
            header_v.pack(fill="x")

            ctk.CTkLabel(
                header_v,
                text=f"{veic['marca']} {veic['modelo']}",
                font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
                text_color=COLOR_TEXT_MAIN
            ).pack(side="left")

            ctk.CTkLabel(
                header_v,
                text=f"Placa: {veic['placa']}",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLOR_ACCENT,
                fg_color="#12251B",
                corner_radius=6,
                padx=8,
                pady=2
            ).pack(side="right")

            detalhes_text = (
                f"Ano: {veic.get('ano', '-')}  |  "
                f"Conector: {veic.get('tipo_conector', '-')}  |  "
                f"Bateria: {veic.get('capacidade_bateria_kwh', 0.0):.1f} kWh"
            )
            ctk.CTkLabel(
                box_v,
                text=detalhes_text,
                font=ctk.CTkFont(size=12),
                text_color=COLOR_TEXT_MUTED,
                anchor="w"
            ).pack(fill="x", pady=(6, 0))

    # ==========================================
    # SEÇÃO: HISTÓRICO DE RECARGAS
    # ==========================================
    recargas_header = ctk.CTkFrame(scroll, fg_color="transparent")
    recargas_header.pack(fill="x", pady=(10, 8))

    ctk.CTkLabel(
        recargas_header,
        text="⚡ Histórico de Recargas",
        font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
        text_color=COLOR_TEXT_MAIN
    ).pack(side="left")

    recargas_container = ctk.CTkFrame(scroll, fg_color="transparent")
    recargas_container.pack(fill="x", pady=(0, 20))

    lista_recargas = database.listar_recargas(usuario_id) if usuario_id else []

    if not lista_recargas:
        vazio_r = ctk.CTkFrame(
            recargas_container,
            fg_color=COLOR_CARD_BG,
            border_color=COLOR_CARD_BORDER,
            border_width=1,
            corner_radius=12
        )
        vazio_r.pack(fill="x", ipady=20)

        ctk.CTkLabel(
            vazio_r,
            text="Nenhuma sessão de recarga registrada até o momento.",
            font=ctk.CTkFont(size=14),
            text_color=COLOR_TEXT_MUTED
        ).pack(pady=(8, 4))

        ctk.CTkButton(
            vazio_r,
            text="⚡ Explorar Eletropostos em Belém e Região",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#182A22",
            hover_color="#223D32",
            text_color=COLOR_ACCENT,
            border_width=1,
            border_color=COLOR_ACCENT,
            corner_radius=8,
            height=34,
            command=abrir_menu
        ).pack(pady=(6, 8))
    else:
        for rec in lista_recargas:
            card_r = ctk.CTkFrame(
                recargas_container,
                fg_color=COLOR_CARD_BG,
                border_color=COLOR_CARD_BORDER,
                border_width=1,
                corner_radius=12
            )
            card_r.pack(fill="x", pady=4)

            box_r = ctk.CTkFrame(card_r, fg_color="transparent")
            box_r.pack(fill="x", padx=16, pady=12)

            # Esquerda: Estação e veículo
            esq = ctk.CTkFrame(box_r, fg_color="transparent")
            esq.pack(side="left", anchor="w")

            ctk.CTkLabel(
                esq,
                text=rec.get("estacao_nome", "Estação EletroBel"),
                font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                text_color=COLOR_TEXT_MAIN
            ).pack(anchor="w")

            data_str = str(rec.get("data_inicio", "-"))[:16]
            veic_nome = rec.get("veiculo_modelo") or "Veículo Elétrico"
            ctk.CTkLabel(
                esq,
                text=f"{veic_nome}  •  Data: {data_str}",
                font=ctk.CTkFont(size=12),
                text_color=COLOR_TEXT_MUTED
            ).pack(anchor="w")

            # Direita: Energia, Valor e Status
            dir_frame = ctk.CTkFrame(box_r, fg_color="transparent")
            dir_frame.pack(side="right", anchor="e")

            ctk.CTkLabel(
                dir_frame,
                text=f"{rec.get('energia_kwh', 0.0):.1f} kWh  |  R$ {rec.get('valor_total', 0.0):.2f}",
                font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                text_color=COLOR_ACCENT
            ).pack(anchor="e")

            ctk.CTkLabel(
                dir_frame,
                text=f"● {rec.get('status', 'Concluída')}",
                font=ctk.CTkFont(size=12),
                text_color="#40C4FF"
            ).pack(anchor="e")


# =====================================================================
# MODAL: CADASTRO DE NOVO VEÍCULO ELÉTRICO
# =====================================================================

def abrir_modal_novo_veiculo(parent, usuario_id, callback_sucesso):
    """Abre modal para o cliente cadastrar um novo veículo elétrico."""
    if not usuario_id:
        messagebox.showerror("Erro", "É necessário estar autenticado para cadastrar veículos.")
        return

    modal = ctk.CTkToplevel(parent)
    modal.title("Cadastrar Novo Veículo Elétrico")
    modal.geometry("460x580")
    modal.minsize(420, 520)
    modal.configure(fg_color=COLOR_BG)
    modal.attributes("-topmost", True)

    frame = ctk.CTkFrame(modal, fg_color=COLOR_CARD_BG, corner_radius=16, border_width=1, border_color=COLOR_CARD_BORDER)
    frame.pack(fill="both", expand=True, padx=20, pady=20)

    ctk.CTkLabel(
        frame,
        text="🚗 Novo Veículo Elétrico",
        font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
        text_color=COLOR_ACCENT
    ).pack(pady=(15, 4))

    ctk.CTkLabel(
        frame,
        text="Preencha os dados do seu automóvel elétrico ou híbrido",
        font=ctk.CTkFont(size=12),
        text_color=COLOR_TEXT_MUTED
    ).pack(pady=(0, 15))

    def criar_campo(rotulo, placeholder):
        ctk.CTkLabel(frame, text=rotulo, font=ctk.CTkFont(size=12, weight="bold"), text_color=COLOR_TEXT_MAIN, anchor="w").pack(fill="x", padx=30, pady=(4, 2))
        entry = ctk.CTkEntry(frame, placeholder_text=placeholder, width=380, height=38, fg_color=COLOR_INPUT_BG, border_color=COLOR_INPUT_BORDER, text_color=COLOR_TEXT_MAIN)
        entry.pack(padx=30, pady=(0, 6))
        return entry

    ent_marca = criar_campo("Marca", "Ex: BYD, GWM, Tesla, Volvo, Nissan")
    ent_modelo = criar_campo("Modelo", "Ex: Dolphin, Haval H6, Model 3")
    ent_placa = criar_campo("Placa", "Ex: BRA2E19")
    ent_ano = criar_campo("Ano de Fabricação", "Ex: 2024")

    # Conector
    ctk.CTkLabel(frame, text="Tipo de Conector", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLOR_TEXT_MAIN, anchor="w").pack(fill="x", padx=30, pady=(4, 2))
    conector_var = ctk.StringVar(value="CCS2 (Carga Rápida DC)")
    ctk.CTkOptionMenu(
        frame,
        values=["CCS2 (Carga Rápida DC)", "Tipo 2 (AC Normal/Wallbox)", "CHAdeMO", "GB/T"],
        variable=conector_var,
        width=380,
        height=38,
        fg_color=COLOR_INPUT_BG,
        button_color="#1F2D3D",
        button_hover_color=COLOR_ACCENT,
        dropdown_fg_color="#18222F"
    ).pack(padx=30, pady=(0, 6))

    # Bateria
    ent_bateria = criar_campo("Capacidade da Bateria (kWh)", "Ex: 44.9 ou 60.0")

    def salvar_veiculo():
        m = ent_marca.get().strip()
        mod = ent_modelo.get().strip()
        p = ent_placa.get().strip()
        ano_str = ent_ano.get().strip()
        conec = conector_var.get().split()[0]
        bat_str = ent_bateria.get().strip()

        if not m or not mod or not p or not ano_str or not bat_str:
            messagebox.showwarning("Atenção", "Por favor, preencha todos os campos do veículo.")
            return

        try:
            ano = int(ano_str)
            bat = float(bat_str)
        except ValueError:
            messagebox.showerror("Erro", "Ano e capacidade da bateria devem ser números válidos.")
            return

        sucesso, msg = database.cadastrar_veiculo(
            usuario_id=usuario_id,
            marca=m,
            modelo=mod,
            placa=p,
            ano=ano,
            tipo_conector=conec,
            capacidade_bateria_kwh=bat
        )

        if sucesso:
            messagebox.showinfo("Sucesso", msg)
            modal.destroy()
            callback_sucesso()
        else:
            messagebox.showerror("Erro", msg)

    ctk.CTkButton(
        frame,
        text="Salvar Veículo",
        font=ctk.CTkFont(size=14, weight="bold"),
        fg_color=COLOR_ACCENT,
        hover_color=COLOR_ACCENT_HOVER,
        text_color="#000000",
        height=40,
        corner_radius=10,
        command=salvar_veiculo
    ).pack(padx=30, pady=(15, 10), fill="x")


# =====================================================================
# GEOLOCALIZAÇÃO E RECOMENDAÇÃO INTELIGENTE DE ELETROPOSTOS PRÓXIMOS
# =====================================================================

PONTOS_REFERENCIA_PA = {
    "📍 Minha Localização Atual (Detectada Automaticamente)": None,
    "Belém — Nazaré / Centro": (-1.4525, -48.4838, "Nazaré, Belém - PA"),
    "Belém — Umarizal / Doca": (-1.4458, -48.4895, "Umarizal, Belém - PA"),
    "Belém — Marco / Av. Almirante Barroso": (-1.4285, -48.4620, "Marco, Belém - PA"),
    "Belém — Guamá / UFPA": (-1.4710, -48.4565, "Guamá, Belém - PA"),
    "Belém — Parque Verde / Augusto Montenegro": (-1.3680, -48.4510, "Parque Verde, Belém - PA"),
    "Ananindeua — Coqueiro / BR-316": (-1.3665, -48.3780, "Coqueiro, Ananindeua - PA"),
    "Ananindeua — Cidade Nova": (-1.3520, -48.4040, "Cidade Nova, Ananindeua - PA"),
}


_CACHE_LOCALIZACAO_USUARIO = None


def identificar_localizacao_usuario():
    """
    Identifica a localização atual do usuário via geolocalização de rede (IP/GPS) com cache
    para abertura instantânea da janela de recomendação.
    """
    global _CACHE_LOCALIZACAO_USUARIO
    if _CACHE_LOCALIZACAO_USUARIO is not None:
        return _CACHE_LOCALIZACAO_USUARIO

    try:
        req = urllib.request.Request(
            "http://ip-api.com/json/?fields=status,country,regionName,city,lat,lon",
            headers={"User-Agent": "EletroBelApp/1.0"},
        )
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            dados = json.loads(resp.read().decode("utf-8", errors="ignore"))
        if dados.get("status") == "success":
            lat = float(dados.get("lat", -1.4480))
            lon = float(dados.get("lon", -48.4850))
            cidade = dados.get("city") or "Belém"
            uf = dados.get("regionName") or "PA"
            # Se a geolocalização de IP cair fora do Pará (ex: VPN nacional), ancora em Belém-PA
            if not (-2.0 <= lat <= -0.8 and -49.0 <= lon <= -47.8):
                _CACHE_LOCALIZACAO_USUARIO = {
                    "lat": -1.4480,
                    "lon": -48.4850,
                    "descricao": f"Belém - PA (Centro / Nazaré • Rede {cidade})",
                    "metodo": "GPS / Rede Local",
                }
                return _CACHE_LOCALIZACAO_USUARIO
            _CACHE_LOCALIZACAO_USUARIO = {
                "lat": lat,
                "lon": lon,
                "descricao": f"{cidade} - {uf} ({lat:.4f}, {lon:.4f})",
                "metodo": "Geolocalização Automática",
            }
            return _CACHE_LOCALIZACAO_USUARIO
    except Exception:
        pass

    _CACHE_LOCALIZACAO_USUARIO = {
        "lat": -1.4480,
        "lon": -48.4850,
        "descricao": "Belém - PA (Centro / Nazaré)",
        "metodo": "Localização Padrão Belém-PA",
    }
    return _CACHE_LOCALIZACAO_USUARIO


def calcular_distancia_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calcula a distância real em quilômetros (fórmula de Haversine) entre dois pontos GPS."""
    raio_terra_km = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    # Fator urbano de arruamento (~1.22x distância linear)
    return round(raio_terra_km * c * 1.22, 2)


def buscar_melhores_postos_proximos(lat_usuario: float, lon_usuario: float, criterio: str = "melhor_opcao"):
    """
    Busca todos os eletropostos do banco MySQL e catálogo integrado de Belém/Ananindeua,
    calculando distância, preço e disponibilidade, e classifica as melhores opções.
    """
    try:
        from mapa_eletroposto import carregar_estacoes_integradas
        postos_base = carregar_estacoes_integradas()
    except Exception:
        postos_base = database.listar_estacoes()

    resultados = []
    for p in postos_base:
        lat_p = float(p.get("lat", -1.4453))
        lon_p = float(p.get("lon", -48.4892))
        preco = float(p.get("preco_kwh", 1.95))
        potencia = float(p.get("potencia_kw", 50.0))
        status = p.get("status", "Disponível")
        acesso = p.get("acesso", "Público")
        qtd_carregadores = int(p.get("qtd_estacoes", 2))

        dist_km = calcular_distancia_km(lat_usuario, lon_usuario, lat_p, lon_p)
        tempo_deslocamento_min = max(2, int(round((dist_km / 28.0) * 60)))

        # 1. Nota de Disponibilidade (0 a 100)
        if status == "Disponível" and acesso == "Público":
            nota_disp = 100.0
        elif status == "Disponível" or acesso == "Uso restrito":
            nota_disp = 60.0
        else:
            nota_disp = 15.0

        # 2. Nota de Distância (0 a 100) — quanto mais próximo, maior a pontuação
        nota_dist = max(5.0, 100.0 - (dist_km * 7.5))

        # 3. Nota de Menor Preço (0 a 100) — faixa referência R$ 1.30 a R$ 2.50/kWh
        nota_preco = max(10.0, min(100.0, ((2.50 - preco) / (2.50 - 1.30)) * 100.0))

        # Score Ponderado (40% Disponibilidade + 35% Menor Distância + 25% Menor Preço)
        score_final = round((nota_disp * 0.40) + (nota_dist * 0.35) + (nota_preco * 0.25), 1)

        item = dict(p)
        item.update({
            "lat": lat_p,
            "lon": lon_p,
            "preco_kwh": preco,
            "potencia_kw": potencia,
            "status": status,
            "acesso": acesso,
            "qtd_estacoes": qtd_carregadores,
            "distancia_km": dist_km,
            "tempo_min": tempo_deslocamento_min,
            "score": score_final,
        })
        resultados.append(item)

    if criterio == "menor_preco":
        resultados.sort(key=lambda x: (x["status"] != "Disponível", x["preco_kwh"], x["distancia_km"]))
    elif criterio == "menor_distancia":
        resultados.sort(key=lambda x: (x["distancia_km"], x["preco_kwh"]))
    elif criterio == "disponibilidade":
        resultados.sort(key=lambda x: (x["status"] != "Disponível", x["acesso"] != "Público", -x["qtd_estacoes"], x["distancia_km"]))
    else:
        # Melhor Opção Geral (Score combinado de Disponibilidade + Distância + Menor Preço)
        resultados.sort(key=lambda x: (-x["score"], x["distancia_km"], x["preco_kwh"]))

    return resultados


def abrir_modal_postos_proximos(parent, usuario: dict = None):
    """
    Abre a janela de Recomendação Inteligente de Eletropostos Próximos na Área do Cliente:
    identifica a localização do usuário e mostra as melhores opções por menor preço,
    distância e disponibilidade dos carregadores.
    """
    loc_detectada = identificar_localizacao_usuario()

    modal = ctk.CTkToplevel(parent)
    modal.title("📍 Eletropostos Próximos — Recomendação Inteligente (EletroBel)")
    modal.geometry("920x680")
    modal.minsize(840, 600)
    modal.configure(fg_color=COLOR_BG)
    modal.transient(parent)
    modal.grab_set()

    # Verifica veículo do usuário para estimar custo de recarga personalizado
    usuario_id = usuario.get("id") if isinstance(usuario, dict) else None
    veiculos_usr = database.listar_veiculos(usuario_id) if usuario_id else []
    veiculo_principal = veiculos_usr[0] if veiculos_usr else None
    bateria_ref_kwh = float(veiculo_principal.get("capacidade_bateria_kwh") or 45.0) if veiculo_principal else 45.0

    # Cabeçalho do Modal
    header = ctk.CTkFrame(
        modal,
        fg_color=COLOR_CARD_BG,
        border_width=1,
        border_color=COLOR_CARD_BORDER,
        corner_radius=14,
    )
    header.pack(fill="x", padx=20, pady=(16, 10))

    top_row = ctk.CTkFrame(header, fg_color="transparent")
    top_row.pack(fill="x", padx=18, pady=(12, 4))

    ctk.CTkLabel(
        top_row,
        text="📍 Melhores Eletropostos Próximos a Você",
        font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
        text_color=COLOR_ACCENT,
    ).pack(side="left")

    lbl_status_loc = ctk.CTkLabel(
        top_row,
        text=f"🛰️ {loc_detectada['metodo']}: {loc_detectada['descricao']}",
        font=ctk.CTkFont(size=12, weight="bold"),
        text_color="#38BDF8",
    )
    lbl_status_loc.pack(side="right")

    # Controles de Localização e Critério de Ordenação
    controls_row = ctk.CTkFrame(header, fg_color="transparent")
    controls_row.pack(fill="x", padx=18, pady=(4, 12))

    ctk.CTkLabel(
        controls_row,
        text="Sua Localização:",
        font=ctk.CTkFont(size=12, weight="bold"),
        text_color=COLOR_TEXT_MUTED,
    ).pack(side="left", padx=(0, 6))

    combo_local = ctk.CTkComboBox(
        controls_row,
        values=list(PONTOS_REFERENCIA_PA.keys()),
        width=320,
        height=32,
        fg_color=COLOR_INPUT_BG,
        border_color=COLOR_INPUT_BORDER,
        button_color=COLOR_ACCENT,
        button_hover_color=COLOR_ACCENT_HOVER,
    )
    combo_local.set("📍 Minha Localização Atual (Detectada Automaticamente)")
    combo_local.pack(side="left", padx=(0, 14))

    ctk.CTkLabel(
        controls_row,
        text="Priorizar por:",
        font=ctk.CTkFont(size=12, weight="bold"),
        text_color=COLOR_TEXT_MUTED,
    ).pack(side="left", padx=(0, 6))

    mapa_criterios = {
        "🏆 Melhor Opção (Preço + Distância + Disponibilidade)": "melhor_opcao",
        "📍 Menor Distância (Mais Próximos)": "menor_distancia",
        "💲 Menor Preço (R$/kWh Mais Barato)": "menor_preco",
        "🟢 Maior Disponibilidade de Carregadores": "disponibilidade",
    }

    combo_criterio = ctk.CTkComboBox(
        controls_row,
        values=list(mapa_criterios.keys()),
        width=310,
        height=32,
        fg_color=COLOR_INPUT_BG,
        border_color=COLOR_INPUT_BORDER,
        button_color=COLOR_ACCENT,
        button_hover_color=COLOR_ACCENT_HOVER,
    )
    combo_criterio.set("🏆 Melhor Opção (Preço + Distância + Disponibilidade)")
    combo_criterio.pack(side="left")

    # Destaques Rápidos (Top 3: Melhor Recomendação, Mais Próximo, Menor Preço)
    destaques_frame = ctk.CTkFrame(modal, fg_color="transparent")
    destaques_frame.pack(fill="x", padx=20, pady=(0, 8))
    destaques_frame.grid_columnconfigure((0, 1, 2), weight=1, uniform="dest")

    # Lista Rolável de Resultados
    lista_scroll = ctk.CTkScrollableFrame(
        modal,
        fg_color="transparent",
        scrollbar_button_color="#1F2D3D",
        scrollbar_button_hover_color=COLOR_ACCENT,
    )
    lista_scroll.pack(fill="both", expand=True, padx=20, pady=(0, 14))

    def abrir_rota(posto):
        lat_u, lon_u, _ = obter_coordenadas_selecionadas()
        url = (
            f"https://www.google.com/maps/dir/?api=1"
            f"&origin={lat_u},{lon_u}"
            f"&destination={posto['lat']},{posto['lon']}"
            f"&travelmode=driving"
        )
        webbrowser.open(url)

    def obter_coordenadas_selecionadas():
        chave = combo_local.get()
        ref = PONTOS_REFERENCIA_PA.get(chave)
        if ref is None:
            return loc_detectada["lat"], loc_detectada["lon"], loc_detectada["descricao"]
        return ref[0], ref[1], ref[2]

    def atualizar_recomendacoes(_=None):
        for w in destaques_frame.winfo_children():
            w.destroy()
        for w in lista_scroll.winfo_children():
            w.destroy()

        lat_u, lon_u, desc_loc = obter_coordenadas_selecionadas()
        lbl_status_loc.configure(text=f"📍 Referência ativa: {desc_loc} ({lat_u:.4f}, {lon_u:.4f})")

        crit_codigo = mapa_criterios.get(combo_criterio.get(), "melhor_opcao")
        postos = buscar_melhores_postos_proximos(lat_u, lon_u, criterio=crit_codigo)
        disponiveis = [p for p in postos if p["status"] == "Disponível"]

        melhor_geral = max(disponiveis or postos, key=lambda x: x["score"])
        mais_proximo = min(disponiveis or postos, key=lambda x: x["distancia_km"])
        mais_barato = min(disponiveis or postos, key=lambda x: x["preco_kwh"])

        resumos_top = [
            ("🏆 Melhor Opção Geral", melhor_geral["nome"], f"Score {melhor_geral['score']}% • {melhor_geral['distancia_km']} km • R$ {melhor_geral['preco_kwh']:.2f}/kWh", COLOR_ACCENT),
            ("📍 Mais Próximo Disponível", mais_proximo["nome"], f"Apenas {mais_proximo['distancia_km']} km (~{mais_proximo['tempo_min']} min) • {mais_proximo['qtd_estacoes']} carregador(es)", "#38BDF8"),
            ("💲 Menor Preço Disponível", mais_barato["nome"], f"R$ {mais_barato['preco_kwh']:.2f}/kWh • {mais_barato['distancia_km']} km de distância", "#FFD700"),
        ]

        for col, (tag, nome_p, detalhe_p, cor_t) in enumerate(resumos_top):
            box = ctk.CTkFrame(
                destaques_frame,
                fg_color=COLOR_CARD_BG,
                border_width=1.5,
                border_color=cor_t if col == 0 else COLOR_CARD_BORDER,
                corner_radius=12,
            )
            box.grid(row=0, column=col, padx=5, pady=2, sticky="nsew")
            ctk.CTkLabel(box, text=tag, font=ctk.CTkFont(size=11, weight="bold"), text_color=cor_t).pack(anchor="w", padx=12, pady=(8, 1))
            ctk.CTkLabel(box, text=nome_p, font=ctk.CTkFont(size=13, weight="bold"), text_color=COLOR_TEXT_MAIN).pack(anchor="w", padx=12)
            ctk.CTkLabel(box, text=detalhe_p, font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack(anchor="w", padx=12, pady=(1, 8))

        # Lista completa classificada
        for idx, p in enumerate(postos, 1):
            destaque_top1 = idx == 1
            card = ctk.CTkFrame(
                lista_scroll,
                fg_color="#152232" if destaque_top1 else COLOR_CARD_BG,
                border_width=1.5 if destaque_top1 else 1,
                border_color=COLOR_ACCENT if destaque_top1 else COLOR_CARD_BORDER,
                corner_radius=12,
            )
            card.pack(fill="x", pady=5, padx=2)

            linha1 = ctk.CTkFrame(card, fg_color="transparent")
            linha1.pack(fill="x", padx=16, pady=(10, 2))

            selo = "🥇 #1 MELHOR OPÇÃO RECOMENDADA" if destaque_top1 else f"#{idx}"
            ctk.CTkLabel(
                linha1,
                text=f"{selo}  —  {p['nome']}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=COLOR_ACCENT if destaque_top1 else COLOR_TEXT_MAIN,
            ).pack(side="left")

            cor_disp = COLOR_ACCENT if p["status"] == "Disponível" else "#FFA500"
            ctk.CTkLabel(
                linha1,
                text=f"● {p['status']} ({p['acesso']})  |   Compatibilidade: {p['score']}%",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=cor_disp,
            ).pack(side="right")

            ctk.CTkLabel(
                card,
                text=f"📍 {p.get('endereco', 'Belém - PA')}",
                font=ctk.CTkFont(size=11),
                text_color=COLOR_TEXT_MUTED,
            ).pack(anchor="w", padx=16, pady=(0, 6))

            linha2 = ctk.CTkFrame(card, fg_color="transparent")
            linha2.pack(fill="x", padx=16, pady=(0, 10))

            # Custo estimado para carregar 80% da bateria do carro do cliente
            custo_recarga_80 = (bateria_ref_kwh * 0.80) * p["preco_kwh"]
            metricas = (
                f"📏 Distância: {p['distancia_km']:.2f} km (~{p['tempo_min']} min)   |   "
                f"💲 Tarifa: R$ {p['preco_kwh']:.2f}/kWh (Carga 80%: ~R$ {custo_recarga_80:.2f})   |   "
                f"⚡ {p['potencia_kw']:g} kW ({p.get('tipo_conector', 'CCS2')}) • {p['qtd_estacoes']} carregador(es)"
            )
            ctk.CTkLabel(
                linha2,
                text=metricas,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#E2E8F0",
            ).pack(side="left")

            ctk.CTkButton(
                linha2,
                text="🧭 Traçar Rota",
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color=COLOR_ACCENT if destaque_top1 else "#1F2D3D",
                hover_color=COLOR_ACCENT_HOVER,
                text_color="#000000" if destaque_top1 else COLOR_TEXT_MAIN,
                corner_radius=8,
                height=28,
                width=115,
                command=lambda posto=p: abrir_rota(posto),
            ).pack(side="right")

    combo_local.configure(command=atualizar_recomendacoes)
    combo_criterio.configure(command=atualizar_recomendacoes)

    atualizar_recomendacoes()



# =====================================================================
# TESTE ISOLADO
# =====================================================================

if __name__ == "__main__":
    database.inicializar_banco()
    app = ctk.CTk()
    admin = database.autenticar_usuario("admin", "123")
    PerfilUsuario(app, admin or {"id": 1, "nome": "Cliente Teste", "email": "teste@eletrobel.com", "usuario": "teste", "tipo": "cliente"}, lambda: print("Voltar ao Menu"))
    app.mainloop()
