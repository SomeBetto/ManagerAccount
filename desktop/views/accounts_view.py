# desktop/views/accounts_view.py
import customtkinter as ctk
from tkinter import messagebox
from ..theme import THEME
from ..services.db_service import DBService
from ..services.totp_service import generate_totp, get_remaining_seconds, get_progress_ratio
from ..services.autologin_service import execute_autologin_async

class AccountCard(ctk.CTkFrame):
    def __init__(self, master, account, on_edit, on_delete, copy_callback, status_callback, view_mode="grid", **kwargs):
        super().__init__(
            master,
            fg_color=THEME["bg_card"],
            border_color=THEME["border_card"],
            border_width=1,
            corner_radius=12,
            **kwargs
        )
        self.account = account
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.copy_callback = copy_callback
        self.status_callback = status_callback
        self.view_mode = view_mode
        self.show_password = False

        if self.view_mode == "grid":
            self._build_grid_ui()
        else:
            self._build_list_ui()

    def _build_grid_ui(self):
        acc = self.account
        acc_id = acc.get('id', '')
        email = acc.get('email', '')
        password = acc.get('password', '')
        pin = acc.get('pin', '')
        otp_token = acc.get('otp_token', '')
        totp_secret = acc.get('totp_secret', '')

        self.grid_columnconfigure(0, weight=1)

        # Fila Superior: Badge ID + Email + Editar/Borrar
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=14, pady=(12, 6))

        badge_id = ctk.CTkLabel(
            header_frame,
            text=f"#{acc_id}",
            fg_color=THEME["primary"],
            text_color="#000000",
            font=ctk.CTkFont(family=THEME["font_family"], size=11, weight="bold"),
            corner_radius=6,
            width=36,
            height=22
        )
        badge_id.pack(side="left", padx=(0, 8))

        lbl_email = ctk.CTkLabel(
            header_frame,
            text=email,
            font=ctk.CTkFont(family=THEME["font_family"], size=13, weight="bold"),
            text_color=THEME["text_main"],
            anchor="w"
        )
        lbl_email.pack(side="left", fill="x", expand=True)

        btn_copy_email = ctk.CTkButton(
            header_frame,
            text="Copiar",
            width=55,
            height=24,
            font=ctk.CTkFont(size=10),
            fg_color="#2A303C",
            hover_color="#3B4252",
            command=lambda: self.copy_callback(email, "Email copiado al portapapeles")
        )
        btn_copy_email.pack(side="left", padx=2)

        btn_edit = ctk.CTkButton(
            header_frame,
            text="✏️",
            width=28,
            height=24,
            fg_color="#2A303C",
            hover_color="#3B4252",
            command=lambda: self.on_edit(self.account)
        )
        btn_edit.pack(side="left", padx=2)

        btn_del = ctk.CTkButton(
            header_frame,
            text="🗑️",
            width=28,
            height=24,
            fg_color=THEME["danger"],
            hover_color=THEME["danger_hover"],
            command=lambda: self.on_delete(acc_id, email)
        )
        btn_del.pack(side="left", padx=(2, 0))

        # Caja de Credenciales (Password + PIN + OTP)
        cred_box = ctk.CTkFrame(self, fg_color=THEME["bg_input"], corner_radius=8)
        cred_box.pack(fill="x", padx=12, pady=(0, 6))
        cred_box.grid_columnconfigure(1, weight=1)

        # Fila Password
        ctk.CTkLabel(cred_box, text="Pass:", font=ctk.CTkFont(size=11, weight="bold"), text_color=THEME["text_muted"]).grid(row=0, column=0, padx=(10, 4), pady=6, sticky="w")
        self.lbl_pw = ctk.CTkLabel(cred_box, text="••••••••", font=ctk.CTkFont(size=12, family="Consolas"), anchor="w")
        self.lbl_pw.grid(row=0, column=1, sticky="w", padx=2)

        self.btn_eye = ctk.CTkButton(cred_box, text="👁️", width=26, height=22, fg_color="transparent", hover_color="#333A4A", command=self._toggle_password)
        self.btn_eye.grid(row=0, column=2, padx=2)

        btn_copy_pw = ctk.CTkButton(cred_box, text="Copiar", width=55, height=22, font=ctk.CTkFont(size=10), fg_color="#2D3748", hover_color="#4A5568", command=lambda: self.copy_callback(password, "Contraseña copiada"))
        btn_copy_pw.grid(row=0, column=3, padx=(2, 8))

        # Fila PIN y OTP
        if pin or otp_token:
            sub_row = ctk.CTkFrame(cred_box, fg_color="transparent")
            sub_row.grid(row=1, column=0, columnspan=4, sticky="ew", padx=8, pady=(0, 6))
            if pin:
                ctk.CTkButton(
                    sub_row,
                    text=f"PIN {pin} 📋",
                    height=24,
                    font=ctk.CTkFont(size=10),
                    fg_color="#2D3748",
                    hover_color="#4A5568",
                    command=lambda: self.copy_callback(pin, "PIN copiado")
                ).pack(side="left", padx=2, fill="x", expand=True)
            if otp_token:
                ctk.CTkButton(
                    sub_row,
                    text="OTP Respaldo 🔑",
                    height=24,
                    font=ctk.CTkFont(size=10),
                    fg_color="#374151",
                    hover_color="#4B5563",
                    command=lambda: self.copy_callback(otp_token, "OTP de Respaldo copiado")
                ).pack(side="left", padx=2, fill="x", expand=True)

        # Caja de TOTP Dinámico
        if totp_secret:
            totp_box = ctk.CTkFrame(self, fg_color="#1E2330", corner_radius=8, border_color="#323B4E", border_width=1)
            totp_box.pack(fill="x", padx=12, pady=(0, 6))

            ctk.CTkLabel(totp_box, text="TOTP Dinámico:", font=ctk.CTkFont(size=10, weight="bold"), text_color=THEME["primary"]).pack(side="left", padx=(10, 4), pady=4)
            self.lbl_totp_code = ctk.CTkLabel(totp_box, text="000 000", font=ctk.CTkFont(family="Consolas", size=14, weight="bold"), text_color="#FFFFFF")
            self.lbl_totp_code.pack(side="left", padx=4)

            self.progress_totp = ctk.CTkProgressBar(totp_box, width=40, height=6, progress_color=THEME["primary"], fg_color="#11141A")
            self.progress_totp.pack(side="left", padx=4)

            self.btn_copy_totp = ctk.CTkButton(
                totp_box,
                text="Copiar TOTP",
                width=80,
                height=24,
                font=ctk.CTkFont(size=10, weight="bold"),
                fg_color=THEME["primary"],
                hover_color=THEME["primary_hover"],
                text_color="#000000",
                command=self._copy_live_totp
            )
            self.btn_copy_totp.pack(side="right", padx=(4, 8), pady=4)

        # Botón Auto-Login inferior a lo ancho
        btn_autologin = ctk.CTkButton(
            self,
            text="🚀 Iniciar Auto-Login",
            height=30,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=THEME["success"],
            hover_color=THEME["success_hover"],
            text_color="#FFFFFF",
            command=lambda: execute_autologin_async(email, password, self.status_callback)
        )
        btn_autologin.pack(fill="x", padx=12, pady=(2, 12))

    def _build_list_ui(self):
        acc = self.account
        acc_id = acc.get('id', '')
        email = acc.get('email', '')
        password = acc.get('password', '')
        pin = acc.get('pin', '')
        otp_token = acc.get('otp_token', '')
        totp_secret = acc.get('totp_secret', '')

        self.grid_columnconfigure(0, weight=1)

        # Fila Superior: ID + Email + Acciones Rápidas
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 6))
        top_frame.grid_columnconfigure(1, weight=1)

        badge_id = ctk.CTkLabel(
            top_frame,
            text=f"#{acc_id}",
            fg_color=THEME["primary"],
            text_color="#000000",
            font=ctk.CTkFont(family=THEME["font_family"], size=11, weight="bold"),
            corner_radius=6,
            width=36,
            height=22
        )
        badge_id.grid(row=0, column=0, padx=(0, 10))

        lbl_email = ctk.CTkLabel(
            top_frame,
            text=email,
            font=ctk.CTkFont(family=THEME["font_family"], size=14, weight="bold"),
            text_color=THEME["text_main"],
            anchor="w"
        )
        lbl_email.grid(row=0, column=1, sticky="w")

        btn_copy_email = ctk.CTkButton(
            top_frame,
            text="Copiar Email",
            width=90,
            height=26,
            font=ctk.CTkFont(size=11),
            fg_color="#2A303C",
            hover_color="#3B4252",
            text_color=THEME["text_main"],
            command=lambda: self.copy_callback(email, "Email copiado al portapapeles")
        )
        btn_copy_email.grid(row=0, column=2, padx=4)

        btn_edit = ctk.CTkButton(
            top_frame,
            text="✏️",
            width=32,
            height=26,
            font=ctk.CTkFont(size=12),
            fg_color="#2A303C",
            hover_color="#3B4252",
            command=lambda: self.on_edit(self.account)
        )
        btn_edit.grid(row=0, column=3, padx=2)

        btn_del = ctk.CTkButton(
            top_frame,
            text="🗑️",
            width=32,
            height=26,
            font=ctk.CTkFont(size=12),
            fg_color=THEME["danger"],
            hover_color=THEME["danger_hover"],
            command=lambda: self.on_delete(acc_id, email)
        )
        btn_del.grid(row=0, column=4, padx=(2, 0))

        # Fila Central: Datos de Credenciales y PIN
        cred_frame = ctk.CTkFrame(self, fg_color=THEME["bg_input"], corner_radius=8)
        cred_frame.grid(row=1, column=0, sticky="ew", padx=16, pady=6)
        cred_frame.grid_columnconfigure((1, 3, 5), weight=1)

        ctk.CTkLabel(cred_frame, text="Password:", font=ctk.CTkFont(size=11, weight="bold"), text_color=THEME["text_muted"]).grid(row=0, column=0, padx=(10, 4), pady=8, sticky="w")
        self.lbl_pw = ctk.CTkLabel(cred_frame, text="••••••••", font=ctk.CTkFont(size=12, family="Consolas"), text_color=THEME["text_main"], anchor="w")
        self.lbl_pw.grid(row=0, column=1, sticky="w", padx=4)

        self.btn_eye = ctk.CTkButton(cred_frame, text="👁️", width=28, height=24, fg_color="transparent", hover_color="#333A4A", command=self._toggle_password)
        self.btn_eye.grid(row=0, column=2, padx=2)

        btn_copy_pw = ctk.CTkButton(cred_frame, text="Copiar", width=60, height=24, font=ctk.CTkFont(size=11), fg_color="#2D3748", hover_color="#4A5568", command=lambda: self.copy_callback(password, "Contraseña copiada"))
        btn_copy_pw.grid(row=0, column=3, padx=(2, 10), sticky="w")

        if pin:
            ctk.CTkLabel(cred_frame, text="PIN:", font=ctk.CTkFont(size=11, weight="bold"), text_color=THEME["text_muted"]).grid(row=0, column=4, padx=(10, 4), pady=8, sticky="w")
            btn_copy_pin = ctk.CTkButton(cred_frame, text=f"{pin} 📋", width=75, height=24, font=ctk.CTkFont(size=11, family="Consolas"), fg_color="#2D3748", hover_color="#4A5568", command=lambda: self.copy_callback(pin, "PIN copiado"))
            btn_copy_pin.grid(row=0, column=5, padx=(2, 10), sticky="w")

        if otp_token:
            btn_copy_otp_token = ctk.CTkButton(cred_frame, text="OTP Respaldo 🔑", width=100, height=24, font=ctk.CTkFont(size=11), fg_color="#374151", hover_color="#4B5563", command=lambda: self.copy_callback(otp_token, "OTP de Respaldo copiado"))
            btn_copy_otp_token.grid(row=0, column=6, padx=(2, 10))

        # Fila Inferior: TOTP Dinámico + Auto Login
        bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        bottom_frame.grid(row=2, column=0, sticky="ew", padx=16, pady=(4, 12))
        bottom_frame.grid_columnconfigure(1, weight=1)

        if totp_secret:
            totp_box = ctk.CTkFrame(bottom_frame, fg_color="#1E2330", corner_radius=8, border_color="#323B4E", border_width=1)
            totp_box.grid(row=0, column=0, sticky="w", padx=(0, 10))

            lbl_totp_title = ctk.CTkLabel(totp_box, text="TOTP Dinámico:", font=ctk.CTkFont(size=11, weight="bold"), text_color=THEME["primary"])
            lbl_totp_title.grid(row=0, column=0, padx=(10, 6), pady=6)

            self.lbl_totp_code = ctk.CTkLabel(totp_box, text="000 000", font=ctk.CTkFont(family="Consolas", size=15, weight="bold"), text_color="#FFFFFF")
            self.lbl_totp_code.grid(row=0, column=1, padx=6, pady=6)

            self.progress_totp = ctk.CTkProgressBar(totp_box, width=50, height=8, progress_color=THEME["primary"], fg_color="#11141A")
            self.progress_totp.grid(row=0, column=2, padx=6, pady=6)

            self.btn_copy_totp = ctk.CTkButton(
                totp_box,
                text="Copiar TOTP",
                width=85,
                height=26,
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color=THEME["primary"],
                hover_color=THEME["primary_hover"],
                text_color="#000000",
                command=self._copy_live_totp
            )
            self.btn_copy_totp.grid(row=0, column=3, padx=(6, 8), pady=6)
        else:
            lbl_no_totp = ctk.CTkLabel(bottom_frame, text="Sin Secreto TOTP configurado", font=ctk.CTkFont(size=11, slant="italic"), text_color=THEME["text_muted"])
            lbl_no_totp.grid(row=0, column=0, sticky="w")

        btn_autologin = ctk.CTkButton(
            bottom_frame,
            text="🚀 Auto-Login",
            width=120,
            height=30,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=THEME["success"],
            hover_color=THEME["success_hover"],
            text_color="#FFFFFF",
            command=lambda: execute_autologin_async(email, password, self.status_callback)
        )
        btn_autologin.grid(row=0, column=2, sticky="e")

    def _toggle_password(self):
        self.show_password = not self.show_password
        if self.show_password:
            self.lbl_pw.configure(text=self.account.get('password', ''))
            self.btn_eye.configure(text="🔒")
        else:
            self.lbl_pw.configure(text="••••••••")
            self.btn_eye.configure(text="👁️")

    def _copy_live_totp(self):
        secret = self.account.get('totp_secret')
        if secret:
            code = generate_totp(secret)
            self.copy_callback(code, f"TOTP {code} copiado al portapapeles")

    def update_totp_tick(self):
        secret = self.account.get('totp_secret')
        if secret and hasattr(self, 'lbl_totp_code'):
            code = generate_totp(secret)
            formatted = f"{code[:3]} {code[3:]}" if len(code) == 6 else code
            self.lbl_totp_code.configure(text=formatted)
            self.progress_totp.set(get_progress_ratio())


class AccountsView(ctk.CTkFrame):
    def __init__(self, master, copy_callback, status_callback, on_count_change=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.copy_callback = copy_callback
        self.status_callback = status_callback
        self.on_count_change = on_count_change
        
        self.accounts = []
        self.cards = []
        self.search_query = ""
        self.current_page = 0
        self.page_size = 20
        self.view_mode = "grid"  # "grid" o "list"

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()
        self.load_accounts()
        self._start_totp_timer()

    def _build_ui(self):
        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.grid(row=0, column=0, sticky="ew", padx=20, pady=(0, 10))
        top_bar.grid_columnconfigure(0, weight=1)

        self.lbl_counter = ctk.CTkLabel(
            top_bar,
            text="Cargando cuentas...",
            font=ctk.CTkFont(family=THEME["font_family"], size=13),
            text_color=THEME["text_muted"]
        )
        self.lbl_counter.grid(row=0, column=0, sticky="w")

        controls_frame = ctk.CTkFrame(top_bar, fg_color="transparent")
        controls_frame.grid(row=0, column=1, sticky="e")

        # Selector Grid / Lista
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

    def load_accounts(self):
        self.accounts = DBService.get_accounts()
        if self.on_count_change:
            self.on_count_change(len(self.accounts))
        self.render_cards()

    def filter_accounts(self, query):
        self.search_query = query.strip().lower()
        self.current_page = 0
        self.render_cards()

    def _prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.render_cards()

    def _next_page(self):
        filtered = self._get_filtered_accounts()
        total_pages = max(1, (len(filtered) + self.page_size - 1) // self.page_size)
        if self.current_page < total_pages - 1:
            self.current_page += 1
            self.render_cards()

    def _get_filtered_accounts(self):
        return [
            a for a in self.accounts
            if not self.search_query or
            self.search_query in str(a.get('email', '')).lower() or
            self.search_query in str(a.get('id', '')).lower() or
            self.search_query in str(a.get('pin', '')).lower()
        ]

    def render_cards(self):
        for card in self.cards:
            card.destroy()
        self.cards.clear()

        filtered = self._get_filtered_accounts()
        total_items = len(filtered)
        total_pages = max(1, (total_items + self.page_size - 1) // self.page_size)

        if self.current_page >= total_pages:
            self.current_page = max(0, total_pages - 1)

        start_idx = self.current_page * self.page_size
        end_idx = min(start_idx + self.page_size, total_items)
        page_items = filtered[start_idx:end_idx]

        self.lbl_counter.configure(
            text=f"Mostrando {start_idx + 1}-{end_idx} de {total_items} cuentas (Total: {len(self.accounts)})" if total_items > 0 else "0 cuentas encontradas"
        )
        self.lbl_page_info.configure(text=f"Pág {self.current_page + 1} / {total_pages}")
        self.btn_prev.configure(state="normal" if self.current_page > 0 else "disabled")
        self.btn_next.configure(state="normal" if self.current_page < total_pages - 1 else "disabled")

        if not page_items:
            lbl_empty = ctk.CTkLabel(
                self.scroll_frame,
                text="No se encontraron cuentas coincidentes.",
                font=ctk.CTkFont(family=THEME["font_family"], size=14, slant="italic"),
                text_color=THEME["text_muted"]
            )
            lbl_empty.pack(pady=40)
            return

        if self.view_mode == "grid":
            columns_count = 2
            for col in range(columns_count):
                self.scroll_frame.grid_columnconfigure(col, weight=1)

            for idx, acc in enumerate(page_items):
                r = idx // columns_count
                c = idx % columns_count
                card = AccountCard(
                    self.scroll_frame,
                    account=acc,
                    on_edit=self.open_edit_dialog,
                    on_delete=self.confirm_delete_account,
                    copy_callback=self.copy_callback,
                    status_callback=self.status_callback,
                    view_mode="grid"
                )
                card.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")
                self.cards.append(card)
        else:
            self.scroll_frame.grid_columnconfigure(0, weight=1)
            for acc in page_items:
                card = AccountCard(
                    self.scroll_frame,
                    account=acc,
                    on_edit=self.open_edit_dialog,
                    on_delete=self.confirm_delete_account,
                    copy_callback=self.copy_callback,
                    status_callback=self.status_callback,
                    view_mode="list"
                )
                card.pack(fill="x", pady=6)
                self.cards.append(card)

        self._tick_totp()

    def _start_totp_timer(self):
        self._tick_totp()
        self.after(1000, self._start_totp_timer)

    def _tick_totp(self):
        for card in self.cards:
            try:
                card.update_totp_tick()
            except Exception:
                pass

    def open_add_dialog(self):
        AccountDialog(self.winfo_toplevel(), title="Nueva Cuenta", on_save=self._on_account_saved)

    def open_edit_dialog(self, account):
        AccountDialog(self.winfo_toplevel(), title=f"Editar Cuenta #{account.get('id')}", account=account, on_save=self._on_account_saved)

    def _on_account_saved(self, account_data, is_edit, acc_id=None):
        if is_edit:
            DBService.update_account(acc_id, account_data)
            self.status_callback("Cuenta actualizada correctamente.")
        else:
            DBService.insert_account(account_data)
            self.status_callback("Cuenta creada exitosamente.")
        self.load_accounts()

    def confirm_delete_account(self, acc_id, email):
        confirm = messagebox.askyesno(
            "Eliminar Cuenta",
            f"¿Estás seguro de que deseas eliminar permanentemente la cuenta:\n\n{email} (#{acc_id})?\n\nEsta acción no se puede deshacer.",
            parent=self.winfo_toplevel()
        )
        if confirm:
            DBService.delete_account(acc_id)
            self.status_callback(f"Cuenta #{acc_id} eliminada.")
            self.load_accounts()


class AccountDialog(ctk.CTkToplevel):
    def __init__(self, master, title="Cuenta", account=None, on_save=None):
        super().__init__(master)
        self.title(title)
        self.account = account or {}
        self.is_edit = bool(account)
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
            text="Detalles de la Cuenta",
            font=ctk.CTkFont(family=THEME["font_family"], size=18, weight="bold"),
            text_color=THEME["primary"]
        )
        title_lbl.pack(pady=(20, 15))

        # Email
        ctk.CTkLabel(self, text="Correo Electrónico / Usuario:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=pad_x)
        self.ent_email = ctk.CTkEntry(self, width=430, height=32, placeholder_text="ejemplo@flyff.com")
        self.ent_email.pack(padx=pad_x, pady=(4, pad_y))
        if self.account.get('email'):
            self.ent_email.insert(0, str(self.account.get('email', '')))

        # Password
        ctk.CTkLabel(self, text="Contraseña:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=pad_x)
        self.ent_password = ctk.CTkEntry(self, width=430, height=32, placeholder_text="Contraseña de la cuenta")
        self.ent_password.pack(padx=pad_x, pady=(4, pad_y))
        if self.account.get('password'):
            self.ent_password.insert(0, str(self.account.get('password', '')))

        # PIN y OTP Respaldo en la misma fila
        row_frame = ctk.CTkFrame(self, fg_color="transparent")
        row_frame.pack(fill="x", padx=pad_x, pady=(0, pad_y))
        row_frame.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(row_frame, text="Bank PIN (4 dígitos):", font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=0, sticky="w", padx=(0, 6))
        ctk.CTkLabel(row_frame, text="OTP Respaldo (Token estático):", font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=1, sticky="w", padx=(6, 0))

        self.ent_pin = ctk.CTkEntry(row_frame, height=32, placeholder_text="1234")
        self.ent_pin.grid(row=1, column=0, sticky="ew", padx=(0, 6), pady=(4, 0))
        if self.account.get('pin'):
            self.ent_pin.insert(0, str(self.account.get('pin', '')))

        self.ent_otp_token = ctk.CTkEntry(row_frame, height=32, placeholder_text="Token estático")
        self.ent_otp_token.grid(row=1, column=1, sticky="ew", padx=(6, 0), pady=(4, 0))
        if self.account.get('otp_token'):
            self.ent_otp_token.insert(0, str(self.account.get('otp_token', '')))

        # Secreto TOTP Dinámico (Base32)
        ctk.CTkLabel(self, text="Secreto OTP Dinámico (Clave Base32 / QR):", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=pad_x)
        self.ent_totp_secret = ctk.CTkEntry(self, width=430, height=32, placeholder_text="ej. JBSWY3DPEHPK3PXP")
        self.ent_totp_secret.pack(padx=pad_x, pady=(4, 20))
        if self.account.get('totp_secret'):
            self.ent_totp_secret.insert(0, str(self.account.get('totp_secret', '')))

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
            text="Guardar Cuenta",
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            text_color="#000000",
            font=ctk.CTkFont(size=13, weight="bold"),
            width=140,
            height=34,
            command=self._save
        )
        btn_save.pack(side="right")

    def _save(self):
        email = self.ent_email.get().strip()
        password = self.ent_password.get().strip()
        if not email or not password:
            messagebox.showwarning("Campos Requeridos", "El correo y la contraseña son obligatorios.", parent=self)
            return

        data = {
            'email': email,
            'password': password,
            'pin': self.ent_pin.get().strip(),
            'otp_token': self.ent_otp_token.get().strip(),
            'totp_secret': self.ent_totp_secret.get().strip()
        }

        if self.on_save:
            self.on_save(data, self.is_edit, self.account.get('id'))

        self.destroy()
