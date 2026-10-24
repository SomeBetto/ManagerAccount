# desktop/views/characters_view.py
import customtkinter as ctk
from tkinter import messagebox
from ..theme import THEME
from ..services.db_service import DBService
from ..services.totp_service import generate_totp

class CharacterCard(ctk.CTkFrame):
    def __init__(self, master, character, account_map, on_edit, on_delete, on_toggle_fav, copy_callback, view_mode="grid", **kwargs):
        super().__init__(
            master,
            fg_color=THEME["bg_card"],
            border_color=THEME["border_card"],
            border_width=1,
            corner_radius=12,
            **kwargs
        )
        self.character = character
        self.account_map = account_map
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.on_toggle_fav = on_toggle_fav
        self.copy_callback = copy_callback
        self.view_mode = view_mode

        if self.view_mode == "grid":
            self._build_grid_ui()
        else:
            self._build_list_ui()

    def _build_grid_ui(self):
        c = self.character
        char_id = c.get('id', '')
        name = c.get('name', '')
        level = c.get('level', 1)
        class_name = c.get('class_name', 'Vagrant')
        is_fav = str(c.get('is_favorite', '')).lower() in ['true', '1', 'si', 'yes']
        acc_id = c.get('account_id')
        linked_acc = self.account_map.get(acc_id, {})
        totp_secret = linked_acc.get('totp_secret', '')
        acc_email = linked_acc.get('email', '')
        password = c.get('password') or linked_acc.get('password', '')
        pin = linked_acc.get('pin', '')

        self.grid_columnconfigure(0, weight=1)

        # 1. Cabecera de la Tarjeta (Favorito + Nombre + Editar/Borrar)
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=14, pady=(12, 4))
        header_frame.grid_columnconfigure(1, weight=1)

        btn_fav = ctk.CTkButton(
            header_frame,
            text="⭐" if is_fav else "☆",
            width=28,
            height=28,
            font=ctk.CTkFont(size=16),
            fg_color="transparent",
            hover_color="#2A303C",
            text_color=THEME["primary"] if is_fav else THEME["text_muted"],
            command=lambda: self.on_toggle_fav(char_id)
        )
        btn_fav.pack(side="left", padx=(0, 6))

        lbl_name = ctk.CTkLabel(
            header_frame,
            text=name,
            font=ctk.CTkFont(family=THEME["font_family"], size=16, weight="bold"),
            text_color=THEME["text_main"],
            anchor="w"
        )
        lbl_name.pack(side="left", fill="x", expand=True)

        btn_edit = ctk.CTkButton(
            header_frame,
            text="✏️",
            width=28,
            height=26,
            fg_color="#2A303C",
            hover_color="#3B4252",
            command=lambda: self.on_edit(self.character)
        )
        btn_edit.pack(side="left", padx=2)

        btn_del = ctk.CTkButton(
            header_frame,
            text="🗑️",
            width=28,
            height=26,
            fg_color=THEME["danger"],
            hover_color=THEME["danger_hover"],
            command=lambda: self.on_delete(char_id, name)
        )
        btn_del.pack(side="left", padx=(2, 0))

        # 2. Badges de Nivel y Clase
        badge_frame = ctk.CTkFrame(self, fg_color="transparent")
        badge_frame.pack(fill="x", padx=14, pady=(0, 6))

        badge_lvl = ctk.CTkLabel(
            badge_frame,
            text=f"Lv. {level}",
            fg_color="#2A3142",
            text_color=THEME["primary"],
            font=ctk.CTkFont(family=THEME["font_family"], size=11, weight="bold"),
            corner_radius=6,
            padx=8,
            pady=2
        )
        badge_lvl.pack(side="left", padx=(0, 6))

        badge_class = ctk.CTkLabel(
            badge_frame,
            text=class_name,
            fg_color="#1E293B",
            text_color="#93C5FD",
            font=ctk.CTkFont(family=THEME["font_family"], size=11, weight="bold"),
            corner_radius=6,
            padx=8,
            pady=2
        )
        badge_class.pack(side="left")

        # 3. Cuenta Vinculada
        acc_text = f"🛡️ {acc_email}" if acc_email else "🛡️ Sin cuenta vinculada"
        lbl_acc = ctk.CTkLabel(
            self,
            text=acc_text,
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_muted"],
            anchor="w"
        )
        lbl_acc.pack(fill="x", padx=14, pady=(0, 8))

        # 4. Panel de Acciones Rápidas (Grid 2x2 de botones)
        action_box = ctk.CTkFrame(self, fg_color=THEME["bg_input"], corner_radius=8)
        action_box.pack(fill="x", padx=12, pady=(0, 12))
        action_box.grid_columnconfigure((0, 1), weight=1)

        # Fila 1: Email y Contraseña
        if acc_email:
            btn_copy_email = ctk.CTkButton(
                action_box,
                text="Copiar Email 📧",
                height=26,
                font=ctk.CTkFont(size=11),
                fg_color="#2A303C",
                hover_color="#3B4252",
                command=lambda e=acc_email: self.copy_callback(e, "Email copiado al portapapeles")
            )
            btn_copy_email.grid(row=0, column=0, padx=4, pady=4, sticky="ew")

        if password:
            btn_copy_pw = ctk.CTkButton(
                action_box,
                text="Copiar Pass 🔑",
                height=26,
                font=ctk.CTkFont(size=11),
                fg_color="#2D3748",
                hover_color="#4A5568",
                command=lambda p=password: self.copy_callback(p, "Contraseña copiada al portapapeles")
            )
            btn_copy_pw.grid(row=0, column=1, padx=4, pady=4, sticky="ew")

        # Fila 2: PIN y TOTP
        if pin:
            btn_copy_pin = ctk.CTkButton(
                action_box,
                text=f"PIN: {pin} 📋",
                height=26,
                font=ctk.CTkFont(size=11),
                fg_color="#2D3748",
                hover_color="#4A5568",
                command=lambda pi=pin: self.copy_callback(pi, "PIN copiado al portapapeles")
            )
            btn_copy_pin.grid(row=1, column=0, padx=4, pady=4, sticky="ew")

        if totp_secret:
            btn_copy_totp = ctk.CTkButton(
                action_box,
                text="Copiar TOTP ⭐",
                height=26,
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color=THEME["primary"],
                hover_color=THEME["primary_hover"],
                text_color="#000000",
                command=lambda s=totp_secret: self._copy_totp(s)
            )
            col_target = 1 if pin else 0
            span = 1 if pin else 2
            btn_copy_totp.grid(row=1, column=col_target, columnspan=span, padx=4, pady=4, sticky="ew")

    def _build_list_ui(self):
        c = self.character
        char_id = c.get('id', '')
        name = c.get('name', '')
        level = c.get('level', 1)
        class_name = c.get('class_name', 'Vagrant')
        is_fav = str(c.get('is_favorite', '')).lower() in ['true', '1', 'si', 'yes']
        acc_id = c.get('account_id')
        linked_acc = self.account_map.get(acc_id, {})
        totp_secret = linked_acc.get('totp_secret', '')
        acc_email = linked_acc.get('email', '')
        password = c.get('password') or linked_acc.get('password', '')
        pin = linked_acc.get('pin', '')

        self.grid_columnconfigure(1, weight=1)

        # Columna 0: Botón Favorito
        btn_fav = ctk.CTkButton(
            self,
            text="⭐" if is_fav else "☆",
            width=36,
            height=36,
            font=ctk.CTkFont(size=18),
            fg_color="transparent",
            hover_color="#2A303C",
            text_color=THEME["primary"] if is_fav else THEME["text_muted"],
            command=lambda: self.on_toggle_fav(char_id)
        )
        btn_fav.grid(row=0, column=0, rowspan=2, padx=(12, 6), pady=12)

        # Columna 1: Info del Personaje
        info_top = ctk.CTkFrame(self, fg_color="transparent")
        info_top.grid(row=0, column=1, sticky="w", pady=(10, 2))

        lbl_name = ctk.CTkLabel(
            info_top,
            text=name,
            font=ctk.CTkFont(family=THEME["font_family"], size=15, weight="bold"),
            text_color=THEME["text_main"]
        )
        lbl_name.pack(side="left", padx=(0, 10))

        badge_lvl = ctk.CTkLabel(
            info_top,
            text=f"Lv. {level}",
            fg_color="#2A3142",
            text_color=THEME["primary"],
            font=ctk.CTkFont(family=THEME["font_family"], size=11, weight="bold"),
            corner_radius=6,
            padx=8,
            pady=2
        )
        badge_lvl.pack(side="left", padx=(0, 6))

        badge_class = ctk.CTkLabel(
            info_top,
            text=class_name,
            fg_color="#1E293B",
            text_color="#93C5FD",
            font=ctk.CTkFont(family=THEME["font_family"], size=11),
            corner_radius=6,
            padx=8,
            pady=2
        )
        badge_class.pack(side="left")

        # Fila inferior de info: Cuenta Vinculada
        info_bottom = ctk.CTkFrame(self, fg_color="transparent")
        info_bottom.grid(row=1, column=1, sticky="w", pady=(0, 10))

        lbl_acc = ctk.CTkLabel(
            info_bottom,
            text=f"🛡️ Cuenta: {acc_email or 'Sin cuenta vinculada'}",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_muted"]
        )
        lbl_acc.pack(side="left")

        # Columna 2: Acciones en Fila
        actions_frame = ctk.CTkFrame(self, fg_color="transparent")
        actions_frame.grid(row=0, column=2, rowspan=2, padx=(10, 16), pady=10)

        if acc_email:
            btn_copy_email = ctk.CTkButton(
                actions_frame,
                text="Copiar Email",
                width=85,
                height=26,
                font=ctk.CTkFont(size=11),
                fg_color="#2A303C",
                hover_color="#3B4252",
                command=lambda e=acc_email: self.copy_callback(e, "Email copiado al portapapeles")
            )
            btn_copy_email.pack(side="left", padx=2)

        if password:
            btn_copy_pw = ctk.CTkButton(
                actions_frame,
                text="Copiar Pass",
                width=80,
                height=26,
                font=ctk.CTkFont(size=11),
                fg_color="#2D3748",
                hover_color="#4A5568",
                command=lambda p=password: self.copy_callback(p, "Contraseña copiada al portapapeles")
            )
            btn_copy_pw.pack(side="left", padx=2)

        if pin:
            btn_copy_pin = ctk.CTkButton(
                actions_frame,
                text=f"PIN {pin}",
                width=70,
                height=26,
                font=ctk.CTkFont(size=11),
                fg_color="#2D3748",
                hover_color="#4A5568",
                command=lambda pi=pin: self.copy_callback(pi, "PIN copiado al portapapeles")
            )
            btn_copy_pin.pack(side="left", padx=2)

        if totp_secret:
            btn_copy_totp = ctk.CTkButton(
                actions_frame,
                text="Copiar TOTP 🔑",
                width=100,
                height=26,
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color=THEME["primary"],
                hover_color=THEME["primary_hover"],
                text_color="#000000",
                command=lambda s=totp_secret: self._copy_totp(s)
            )
            btn_copy_totp.pack(side="left", padx=2)

        btn_edit = ctk.CTkButton(
            actions_frame,
            text="✏️",
            width=30,
            height=26,
            fg_color="#2A303C",
            hover_color="#3B4252",
            command=lambda: self.on_edit(self.character)
        )
        btn_edit.pack(side="left", padx=2)

        btn_del = ctk.CTkButton(
            actions_frame,
            text="🗑️",
            width=30,
            height=26,
            fg_color=THEME["danger"],
            hover_color=THEME["danger_hover"],
            command=lambda: self.on_delete(char_id, name)
        )
        btn_del.pack(side="left", padx=(2, 0))

    def _copy_totp(self, secret):
        code = generate_totp(secret)
        self.copy_callback(code, f"TOTP {code} copiado al portapapeles")


class CharactersView(ctk.CTkFrame):
    def __init__(self, master, copy_callback, status_callback, on_count_change=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.copy_callback = copy_callback
        self.status_callback = status_callback
        self.on_count_change = on_count_change

        self.characters = []
        self.accounts = []
        self.account_map = {}
        self.cards = []
        self.search_query = ""
        self.current_page = 0
        self.page_size = 20
        self.view_mode = "grid"  # "grid" o "list"

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()
        self.load_data()

    def _build_ui(self):
        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.grid(row=0, column=0, sticky="ew", padx=20, pady=(0, 10))
        top_bar.grid_columnconfigure(0, weight=1)

        self.lbl_counter = ctk.CTkLabel(
            top_bar,
            text="Cargando personajes...",
            font=ctk.CTkFont(family=THEME["font_family"], size=13),
            text_color=THEME["text_muted"]
        )
        self.lbl_counter.grid(row=0, column=0, sticky="w")

        # Controles superiores: Selector de Vista (Grid/Lista) + Paginación
        controls_frame = ctk.CTkFrame(top_bar, fg_color="transparent")
        controls_frame.grid(row=0, column=1, sticky="e")

        # Selector de Modo de Visualización
        self.mode_selector = ctk.CTkSegmentedButton(
            controls_frame,
            values=["🔲 Cuadrícula", "📄 Lista"],
            font=ctk.CTkFont(size=11, weight="bold"),
            selected_color=THEME["primary"],
            selected_hover_color=THEME["primary_hover"],
            text_color="#FFFFFF",
            command=self._on_mode_change
        )
        self.mode_selector.set("🔲 Cuadrícula")
        self.mode_selector.pack(side="left", padx=(0, 12))

        # Paginación
        self.btn_prev = ctk.CTkButton(
            controls_frame,
            text="◀ Anterior",
            width=75,
            height=28,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#2A303C",
            hover_color="#3B4252",
            command=self._prev_page
        )
        self.btn_prev.pack(side="left", padx=3)

        self.lbl_page_info = ctk.CTkLabel(
            controls_frame,
            text="Pág 1 / 1",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=THEME["primary"]
        )
        self.lbl_page_info.pack(side="left", padx=6)

        self.btn_next = ctk.CTkButton(
            controls_frame,
            text="Siguiente ▶",
            width=75,
            height=28,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#2A303C",
            hover_color="#3B4252",
            command=self._next_page
        )
        self.btn_next.pack(side="left", padx=3)

        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 10))

    def _on_mode_change(self, value):
        self.view_mode = "grid" if "Cuadrícula" in value else "list"
        self.render_cards()

    def load_data(self):
        self.characters = DBService.get_characters()
        self.accounts = DBService.get_accounts()
        self.account_map = {}
        for a in self.accounts:
            try:
                aid = int(a.get('id', 0))
                if aid:
                    self.account_map[aid] = a
            except Exception:
                pass

        if self.on_count_change:
            self.on_count_change(len(self.characters))
        self.render_cards()

    def filter_characters(self, query):
        self.search_query = query.strip().lower()
        self.current_page = 0
        self.render_cards()

    def _prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.render_cards()

    def _next_page(self):
        filtered = self._get_filtered_characters()
        total_pages = max(1, (len(filtered) + self.page_size - 1) // self.page_size)
        if self.current_page < total_pages - 1:
            self.current_page += 1
            self.render_cards()

    def _get_filtered_characters(self):
        filtered = [
            c for c in self.characters
            if not self.search_query or
            self.search_query in str(c.get('name', '')).lower() or
            self.search_query in str(c.get('class_name', '')).lower() or
            self.search_query in str(c.get('level', '')).lower()
        ]

        def sort_key(c):
            is_fav = str(c.get('is_favorite', '')).lower() in ['true', '1', 'si', 'yes']
            try:
                lvl = int(c.get('level', 0))
            except Exception:
                lvl = 0
            return (1 if is_fav else 0, lvl)

        filtered.sort(key=sort_key, reverse=True)
        return filtered

    def render_cards(self):
        for card in self.cards:
            card.destroy()
        self.cards.clear()

        filtered = self._get_filtered_characters()
        total_items = len(filtered)
        total_pages = max(1, (total_items + self.page_size - 1) // self.page_size)

        if self.current_page >= total_pages:
            self.current_page = max(0, total_pages - 1)

        start_idx = self.current_page * self.page_size
        end_idx = min(start_idx + self.page_size, total_items)
        page_items = filtered[start_idx:end_idx]

        self.lbl_counter.configure(
            text=f"Mostrando {start_idx + 1}-{end_idx} de {total_items} personajes (Total: {len(self.characters)})" if total_items > 0 else "0 personajes encontrados"
        )
        self.lbl_page_info.configure(text=f"Pág {self.current_page + 1} / {total_pages}")
        self.btn_prev.configure(state="normal" if self.current_page > 0 else "disabled")
        self.btn_next.configure(state="normal" if self.current_page < total_pages - 1 else "disabled")

        if not page_items:
            lbl_empty = ctk.CTkLabel(
                self.scroll_frame,
                text="No se encontraron personajes coincidentes.",
                font=ctk.CTkFont(family=THEME["font_family"], size=14, slant="italic"),
                text_color=THEME["text_muted"]
            )
            lbl_empty.pack(pady=40)
            return

        # Configurar contenedor según modo Grid o Lista
        if self.view_mode == "grid":
            columns_count = 2
            for col in range(columns_count):
                self.scroll_frame.grid_columnconfigure(col, weight=1)

            for idx, char in enumerate(page_items):
                r = idx // columns_count
                c = idx % columns_count
                card = CharacterCard(
                    self.scroll_frame,
                    character=char,
                    account_map=self.account_map,
                    on_edit=self.open_edit_dialog,
                    on_delete=self.confirm_delete,
                    on_toggle_fav=self.toggle_fav,
                    copy_callback=self.copy_callback,
                    view_mode="grid"
                )
                card.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")
                self.cards.append(card)
        else:
            self.scroll_frame.grid_columnconfigure(0, weight=1)
            for char in page_items:
                card = CharacterCard(
                    self.scroll_frame,
                    character=char,
                    account_map=self.account_map,
                    on_edit=self.open_edit_dialog,
                    on_delete=self.confirm_delete,
                    on_toggle_fav=self.toggle_fav,
                    copy_callback=self.copy_callback,
                    view_mode="list"
                )
                card.pack(fill="x", pady=6)
                self.cards.append(card)

    def toggle_fav(self, char_id):
        DBService.toggle_favorite_character(char_id)
        self.load_data()

    def open_add_dialog(self):
        CharacterDialog(self.winfo_toplevel(), title="Nuevo Personaje", accounts=self.accounts, on_save=self._on_saved)

    def open_edit_dialog(self, character):
        CharacterDialog(self.winfo_toplevel(), title=f"Editar Personaje: {character.get('name')}", character=character, accounts=self.accounts, on_save=self._on_saved)

    def _on_saved(self, char_data, is_edit, char_id=None):
        if is_edit:
            DBService.update_character(char_id, char_data)
            self.status_callback("Personaje actualizado.")
        else:
            DBService.insert_character(char_data)
            self.status_callback("Personaje creado.")
        self.load_data()

    def confirm_delete(self, char_id, name):
        confirm = messagebox.askyesno(
            "Eliminar Personaje",
            f"¿Estás seguro de que deseas eliminar permanentemente a:\n\n{name} (#{char_id})?",
            parent=self.winfo_toplevel()
        )
        if confirm:
            DBService.delete_character(char_id)
            self.status_callback(f"Personaje #{char_id} eliminado.")
            self.load_data()


class CharacterDialog(ctk.CTkToplevel):
    def __init__(self, master, title="Personaje", character=None, accounts=None, on_save=None):
        super().__init__(master)
        self.title(title)
        self.character = character or {}
        self.accounts = accounts or []
        self.is_edit = bool(character)
        self.on_save = on_save

        self.geometry("480x420")
        self.resizable(False, False)
        self.configure(fg_color=THEME["bg_content"])
        self.transient(master)
        self.grab_set()

        self.bind("<Escape>", lambda e: self.destroy())
        self._build_ui()

    def _build_ui(self):
        pad_x = 24
        pad_y = 10

        title_lbl = ctk.CTkLabel(
            self,
            text="Datos del Personaje",
            font=ctk.CTkFont(family=THEME["font_family"], size=18, weight="bold"),
            text_color=THEME["primary"]
        )
        title_lbl.pack(pady=(20, 15))

        # Nombre
        ctk.CTkLabel(self, text="Nombre del Personaje:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=pad_x)
        self.ent_name = ctk.CTkEntry(self, width=430, height=32, placeholder_text="ej. SwordMaster")
        self.ent_name.pack(padx=pad_x, pady=(4, pad_y))
        if self.character.get('name'):
            self.ent_name.insert(0, str(self.character.get('name', '')))

        # Nivel y Clase en la misma fila
        row_class = ctk.CTkFrame(self, fg_color="transparent")
        row_class.pack(fill="x", padx=pad_x, pady=(0, pad_y))
        row_class.grid_columnconfigure(0, weight=1)
        row_class.grid_columnconfigure(1, weight=2)

        ctk.CTkLabel(row_class, text="Nivel:", font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=0, sticky="w", padx=(0, 6))
        ctk.CTkLabel(row_class, text="Clase:", font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=1, sticky="w", padx=(6, 0))

        self.ent_level = ctk.CTkEntry(row_class, height=32, placeholder_text="60")
        self.ent_level.grid(row=1, column=0, sticky="ew", padx=(0, 6), pady=(4, 0))
        self.ent_level.insert(0, str(self.character.get('level', 1)))

        classes = [
            "Vagrant", "Mercenary", "Acrobat", "Magician", "Assist",
            "Knight", "Blade", "Jester", "Ranger", "Psykeeper", "Elementor",
            "Ringmaster", "Billposter"
        ]
        curr_class = self.character.get('class_name', 'Vagrant')
        if curr_class not in classes:
            classes.append(curr_class)

        self.opt_class = ctk.CTkOptionMenu(row_class, values=classes, height=32, fg_color=THEME["bg_input"], button_color="#2B303C")
        self.opt_class.set(curr_class)
        self.opt_class.grid(row=1, column=1, sticky="ew", padx=(6, 0), pady=(4, 0))

        # Cuenta Asociada
        ctk.CTkLabel(self, text="Cuenta Vinculada:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=pad_x)
        
        acc_options = ["Ninguna"]
        self.acc_id_map = {"Ninguna": None}
        for a in self.accounts:
            label = f"#{a.get('id')} - {a.get('email')}"
            acc_options.append(label)
            self.acc_id_map[label] = a.get('id')

        curr_acc_label = "Ninguna"
        char_acc_id = self.character.get('account_id')
        if char_acc_id:
            for opt, aid in self.acc_id_map.items():
                if aid == char_acc_id:
                    curr_acc_label = opt
                    break

        self.opt_account = ctk.CTkOptionMenu(self, values=acc_options, width=430, height=32, fg_color=THEME["bg_input"], button_color="#2B303C")
        self.opt_account.set(curr_acc_label)
        self.opt_account.pack(padx=pad_x, pady=(4, 25))

        # Botones Guardar y Cancelar
        btn_box = ctk.CTkFrame(self, fg_color="transparent")
        btn_box.pack(fill="x", padx=pad_x)

        btn_cancel = ctk.CTkButton(
            btn_box,
            text="Cancelar",
            fg_color="#374151",
            hover_color="#4B5563",
            width=120,
            height=34,
            command=self.destroy
        )
        btn_cancel.pack(side="left")

        btn_save = ctk.CTkButton(
            btn_box,
            text="Guardar Personaje",
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            text_color="#000000",
            font=ctk.CTkFont(size=13, weight="bold"),
            width=150,
            height=34,
            command=self._save
        )
        btn_save.pack(side="right")

    def _save(self):
        name = self.ent_name.get().strip()
        if not name:
            messagebox.showwarning("Campo Requerido", "El nombre del personaje es obligatorio.", parent=self)
            return

        level_str = self.ent_level.get().strip()
        try:
            level = int(level_str)
        except ValueError:
            level = 1

        selected_acc_label = self.opt_account.get()
        account_id = self.acc_id_map.get(selected_acc_label)

        data = {
            'name': name,
            'level': level,
            'class_name': self.opt_class.get(),
            'account_id': account_id
        }

        if self.on_save:
            self.on_save(data, self.is_edit, self.character.get('id'))

        self.destroy()
