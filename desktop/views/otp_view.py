# desktop/views/otp_view.py
import customtkinter as ctk
from ..theme import THEME
from ..services.db_service import DBService
from ..services.totp_service import generate_totp, get_remaining_seconds, get_progress_ratio

class OTPView(ctk.CTkFrame):
    def __init__(self, master, copy_callback, status_callback, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.copy_callback = copy_callback
        self.status_callback = status_callback
        self.cards = []

        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()
        self.load_data()
        self._start_timer()

    def _build_ui(self):
        # Cabecera con temporizador global en vivo
        header_card = ctk.CTkFrame(self, fg_color=THEME["bg_card"], border_color=THEME["border_card"], border_width=1, corner_radius=10)
        header_card.grid(row=0, column=0, sticky="ew", padx=20, pady=(0, 15))
        header_card.grid_columnconfigure(1, weight=1)

        lbl_title = ctk.CTkLabel(
            header_card,
            text="🔑 Generador OTP Dinámico (RFC 6238)",
            font=ctk.CTkFont(family=THEME["font_family"], size=16, weight="bold"),
            text_color=THEME["primary"]
        )
        lbl_title.grid(row=0, column=0, padx=16, pady=12, sticky="w")

        # Indicador de tiempo restante
        timer_box = ctk.CTkFrame(header_card, fg_color="transparent")
        timer_box.grid(row=0, column=2, padx=16, pady=12, sticky="e")

        self.lbl_countdown = ctk.CTkLabel(
            timer_box,
            text="30s",
            font=ctk.CTkFont(family="Consolas", size=14, weight="bold"),
            text_color=THEME["primary"]
        )
        self.lbl_countdown.pack(side="left", padx=(0, 10))

        self.global_progress = ctk.CTkProgressBar(
            timer_box,
            width=140,
            height=10,
            progress_color=THEME["primary"],
            fg_color="#1E2330"
        )
        self.global_progress.pack(side="left")

        # Probador rápido de cualquier clave Base32
        tester_frame = ctk.CTkFrame(self, fg_color=THEME["bg_input"], corner_radius=8)
        tester_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 15))
        tester_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            tester_frame,
            text="Probar Clave Base32:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=THEME["text_muted"]
        ).grid(row=0, column=0, padx=12, pady=10)

        self.ent_test_secret = ctk.CTkEntry(
            tester_frame,
            placeholder_text="Pega un secreto Base32 aquí para generar código en tiempo real...",
            height=32
        )
        self.ent_test_secret.grid(row=0, column=1, sticky="ew", padx=6, pady=10)
        self.ent_test_secret.bind("<KeyRelease>", lambda e: self._update_test_code())

        self.lbl_test_code = ctk.CTkLabel(
            tester_frame,
            text="------",
            font=ctk.CTkFont(family="Consolas", size=16, weight="bold"),
            text_color=THEME["primary"],
            width=90
        )
        self.lbl_test_code.grid(row=0, column=2, padx=6, pady=10)

        btn_copy_test = ctk.CTkButton(
            tester_frame,
            text="Copiar",
            width=70,
            height=30,
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            text_color="#000000",
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._copy_test_code
        )
        btn_copy_test.grid(row=0, column=3, padx=(0, 12), pady=10)

        # Scroll de cuentas con TOTP
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 10))
        self.scroll_frame.grid_columnconfigure(0, weight=1)

    def load_data(self):
        for c in self.cards:
            c.destroy()
        self.cards.clear()

        accounts = DBService.get_accounts()
        totp_accounts = [a for a in accounts if a.get('totp_secret')]

        if not totp_accounts:
            lbl_empty = ctk.CTkLabel(
                self.scroll_frame,
                text="No hay cuentas con Secreto TOTP configurado.\nPuedes agregarlo editando cualquier cuenta en la sección 'Cuentas'.",
                font=ctk.CTkFont(size=13, slant="italic"),
                text_color=THEME["text_muted"]
            )
            lbl_empty.pack(pady=40)
            return

        for acc in totp_accounts:
            card = ctk.CTkFrame(
                self.scroll_frame,
                fg_color=THEME["bg_card"],
                border_color=THEME["border_card"],
                border_width=1,
                corner_radius=10
            )
            card.pack(fill="x", pady=5)
            card.grid_columnconfigure(1, weight=1)

            # Badge ID
            ctk.CTkLabel(
                card,
                text=f"#{acc.get('id')}",
                fg_color=THEME["primary"],
                text_color="#000000",
                font=ctk.CTkFont(size=11, weight="bold"),
                corner_radius=4,
                width=34,
                height=22
            ).grid(row=0, column=0, padx=14, pady=12)

            # Email y Secreto enmascarado
            info_frame = ctk.CTkFrame(card, fg_color="transparent")
            info_frame.grid(row=0, column=1, sticky="w", pady=12)

            ctk.CTkLabel(
                info_frame,
                text=acc.get('email', ''),
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=THEME["text_main"]
            ).pack(anchor="w")

            sec = str(acc.get('totp_secret', ''))
            masked = f"{sec[:4]}••••{sec[-4:]}" if len(sec) >= 8 else "••••"
            ctk.CTkLabel(
                info_frame,
                text=f"Clave: {masked}",
                font=ctk.CTkFont(size=11, family="Consolas"),
                text_color=THEME["text_muted"]
            ).pack(anchor="w")

            # Código dinámico
            lbl_code = ctk.CTkLabel(
                card,
                text="000 000",
                font=ctk.CTkFont(family="Consolas", size=18, weight="bold"),
                text_color=THEME["text_gold"]
            )
            lbl_code.grid(row=0, column=2, padx=16, pady=12)

            # Botón copiar
            btn_copy = ctk.CTkButton(
                card,
                text="Copiar TOTP 📋",
                width=110,
                height=30,
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color=THEME["primary"],
                hover_color=THEME["primary_hover"],
                text_color="#000000",
                command=lambda s=sec: self._copy_code(s)
            )
            btn_copy.grid(row=0, column=3, padx=16, pady=12)

            self.cards.append((card, lbl_code, sec))

        self._tick()

    def _copy_code(self, secret):
        code = generate_totp(secret)
        self.copy_callback(code, f"TOTP {code} copiado al portapapeles")

    def _copy_test_code(self):
        secret = self.ent_test_secret.get().strip()
        if secret:
            code = generate_totp(secret)
            self.copy_callback(code, f"TOTP {code} copiado")

    def _update_test_code(self):
        secret = self.ent_test_secret.get().strip()
        if secret:
            code = generate_totp(secret)
            formatted = f"{code[:3]} {code[3:]}" if len(code) == 6 else code
            self.lbl_test_code.configure(text=formatted)
        else:
            self.lbl_test_code.configure(text="------")

    def _start_timer(self):
        self._tick()
        self.after(1000, self._start_timer)

    def _tick(self):
        rem = get_remaining_seconds()
        ratio = get_progress_ratio()

        self.lbl_countdown.configure(text=f"{rem}s")
        self.global_progress.set(ratio)

        for card, lbl_code, secret in self.cards:
            try:
                code = generate_totp(secret)
                formatted = f"{code[:3]} {code[3:]}" if len(code) == 6 else code
                lbl_code.configure(text=formatted)
            except Exception:
                pass

        self._update_test_code()
