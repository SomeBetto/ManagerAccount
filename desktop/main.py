# desktop/main.py
import os
import sys
import ctypes

# Asegurar rutas de importación
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
BACKEND_DIR = os.path.join(PROJECT_ROOT, 'backend')

for path in [PROJECT_ROOT, BACKEND_DIR, CURRENT_DIR]:
    if path not in sys.path:
        sys.path.insert(0, path)

# DPI Awareness en Windows
def init_dpi():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

init_dpi()

import customtkinter as ctk
from desktop.theme import THEME
from desktop.services.db_service import DBService
from desktop.views.accounts_view import AccountsView
from desktop.views.characters_view import CharactersView
from desktop.views.favorites_view import FavoritesView
from desktop.views.otp_view import OTPView
from desktop.views.timers_view import TimersView
from desktop.views.coupons_view import CouponsView
from desktop.views.settings_view import SettingsView

class FlyffDesktopApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configuración de apariencia
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Flyff Account Manager - Edición de Escritorio")
        self.geometry("1180x750")
        self.minsize(980, 620)
        self.configure(fg_color=THEME["bg_dark"])

        # Icono de la ventana si existe
        ico_path = os.path.join(PROJECT_ROOT, "frontend", "flyff.ico")
        if os.path.exists(ico_path):
            try:
                self.iconbitmap(ico_path)
            except Exception:
                pass

        # Inicializar DB
        DBService.init()

        # Estado de navegación
        self.current_section = "accounts"
        self.views = {}
        self.nav_buttons = {}

        # Atajo global Escape
        self.bind("<Escape>", self._on_escape)

        # Construir Interfaz
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)  # Status bar
        self.grid_columnconfigure(1, weight=1)

        self._build_sidebar()
        self._build_header_and_content()
        self._build_statusbar()

        # Mostrar vista inicial
        self.switch_view("accounts")

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(
            self,
            width=240,
            fg_color=THEME["bg_sidebar"],
            corner_radius=0,
            border_color="#1E232E",
            border_width=1
        )
        sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        sidebar.grid_rowconfigure(7, weight=1)

        # Logo / Título
        logo_box = ctk.CTkFrame(sidebar, fg_color="transparent")
        logo_box.grid(row=0, column=0, padx=20, pady=(24, 20), sticky="ew")

        ctk.CTkLabel(
            logo_box,
            text="⚔️ FLYFF",
            font=ctk.CTkFont(family=THEME["font_family"], size=22, weight="bold"),
            text_color=THEME["primary"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            logo_box,
            text="Manager Account Desktop",
            font=ctk.CTkFont(family=THEME["font_family"], size=12),
            text_color=THEME["text_muted"]
        ).pack(anchor="w")

        # Botones de Navegación
        nav_items = [
            ("accounts", "🛡️  Cuentas"),
            ("characters", "🧙  Personajes"),
            ("favorites", "⭐  Favoritos"),
            ("otp", "🔑  Generador OTP"),
            ("timers", "⏱️  Contadores"),
            ("coupons", "🏷️  Cupones"),
            ("settings", "⚙️  Configuración"),
        ]

        for idx, (sec_id, label) in enumerate(nav_items, start=1):
            btn = ctk.CTkButton(
                sidebar,
                text=label,
                anchor="w",
                height=40,
                corner_radius=8,
                font=ctk.CTkFont(family=THEME["font_family"], size=13, weight="bold"),
                fg_color="transparent",
                hover_color=THEME["bg_card"],
                text_color=THEME["text_main"],
                command=lambda s=sec_id: self.switch_view(s)
            )
            btn.grid(row=idx, column=0, padx=12, pady=4, sticky="ew")
            self.nav_buttons[sec_id] = btn

        # Footer de la Sidebar: Info de Excel
        footer = ctk.CTkFrame(sidebar, fg_color="#141822", corner_radius=8)
        footer.grid(row=8, column=0, padx=12, pady=16, sticky="ew")

        ctk.CTkLabel(
            footer,
            text="📁 Excel Conectado",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=THEME["success"]
        ).pack(anchor="w", padx=10, pady=(8, 2))

        self.lbl_sidebar_stats = ctk.CTkLabel(
            footer,
            text="Cargando...",
            font=ctk.CTkFont(size=11),
            text_color=THEME["text_muted"]
        )
        self.lbl_sidebar_stats.pack(anchor="w", padx=10, pady=(0, 8))

    def _build_header_and_content(self):
        # Contenedor Derecho (Header + Contenido)
        main_container = ctk.CTkFrame(self, fg_color=THEME["bg_content"], corner_radius=0)
        main_container.grid(row=0, column=1, sticky="nsew")
        main_container.grid_rowconfigure(1, weight=1)
        main_container.grid_columnconfigure(0, weight=1)

        # Header Superior
        header = ctk.CTkFrame(main_container, fg_color=THEME["bg_dark"], height=64, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        # Título de Sección
        self.lbl_header_title = ctk.CTkLabel(
            header,
            text="Cuentas",
            font=ctk.CTkFont(family=THEME["font_family"], size=20, weight="bold"),
            text_color=THEME["text_main"]
        )
        self.lbl_header_title.grid(row=0, column=0, padx=24, pady=16, sticky="w")

        # Barra de Búsqueda Dinámica
        search_box = ctk.CTkFrame(header, fg_color="transparent")
        search_box.grid(row=0, column=1, sticky="ew", padx=16)
        search_box.grid_columnconfigure(0, weight=1)

        self.ent_search = ctk.CTkEntry(
            search_box,
            placeholder_text="🔍 Buscar cuentas o personajes en tiempo real...",
            height=34,
            corner_radius=8,
            fg_color=THEME["bg_input"],
            border_color=THEME["border_card"]
        )
        self.ent_search.grid(row=0, column=0, sticky="ew")
        self.ent_search.bind("<KeyRelease>", self._on_search_key)

        # Botones de Acción Contextuales en el Header (Regla 3 de AGENTS.md)
        action_box = ctk.CTkFrame(header, fg_color="transparent")
        action_box.grid(row=0, column=2, padx=(8, 24), pady=14, sticky="e")

        self.btn_add_account = ctk.CTkButton(
            action_box,
            text="+ Nueva Cuenta",
            width=135,
            height=34,
            font=ctk.CTkFont(family=THEME["font_family"], size=12, weight="bold"),
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            text_color="#000000",
            command=self._on_click_add_account
        )

        self.btn_add_character = ctk.CTkButton(
            action_box,
            text="+ Nuevo Personaje",
            width=145,
            height=34,
            font=ctk.CTkFont(family=THEME["font_family"], size=12, weight="bold"),
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            text_color="#000000",
            command=self._on_click_add_character
        )

        # Contenedor de las vistas
        self.view_container = ctk.CTkFrame(main_container, fg_color="transparent")
        self.view_container.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        self.view_container.grid_rowconfigure(0, weight=1)
        self.view_container.grid_columnconfigure(0, weight=1)

    def _build_statusbar(self):
        statusbar = ctk.CTkFrame(self, fg_color=THEME["bg_sidebar"], height=28, corner_radius=0)
        statusbar.grid(row=1, column=1, sticky="ew")
        statusbar.grid_columnconfigure(0, weight=1)

        self.lbl_status = ctk.CTkLabel(
            statusbar,
            text="Listo.",
            font=ctk.CTkFont(family=THEME["font_family"], size=11),
            text_color=THEME["text_muted"]
        )
        self.lbl_status.grid(row=0, column=0, padx=16, pady=4, sticky="w")

        # Tostada flotante temporal para copiado
        self.lbl_toast = ctk.CTkLabel(
            statusbar,
            text="",
            font=ctk.CTkFont(family=THEME["font_family"], size=11, weight="bold"),
            text_color=THEME["primary"]
        )
        self.lbl_toast.grid(row=0, column=1, padx=16, pady=4, sticky="e")

    def switch_view(self, section_name):
        self.current_section = section_name

        # Actualizar estilo de botones del sidebar
        for sec, btn in self.nav_buttons.items():
            if sec == section_name:
                btn.configure(fg_color=THEME["bg_card"], text_color=THEME["primary"])
            else:
                btn.configure(fg_color="transparent", text_color=THEME["text_main"])

        # Actualizar visibilidad de botones del header según Regla 3 de AGENTS.md
        # "El botón + Nueva Cuenta se muestra ÚNICAMENTE cuando la vista activa es accounts"
        # "El botón + Nuevo Personaje se muestra ÚNICAMENTE cuando la vista activa es characters"
        self.btn_add_account.pack_forget()
        self.btn_add_character.pack_forget()

        titles = {
            "accounts": "Gestión de Cuentas",
            "characters": "Gestión de Personajes",
            "favorites": "Personajes Favoritos",
            "otp": "Generador de Códigos TOTP",
            "timers": "Contadores de Respawn",
            "coupons": "Cupones y Promociones",
            "settings": "Configuración del Sistema"
        }
        self.lbl_header_title.configure(text=titles.get(section_name, section_name.capitalize()))

        if section_name == "accounts":
            self.btn_add_account.pack(side="right")
            self.ent_search.configure(placeholder_text="🔍 Buscar cuentas por email, ID o PIN...")
        elif section_name == "characters":
            self.btn_add_character.pack(side="right")
            self.ent_search.configure(placeholder_text="🔍 Buscar personajes por nombre o clase...")
        elif section_name == "favorites":
            self.ent_search.configure(placeholder_text="🔍 Buscar en favoritos por nombre o clase...")
        else:
            self.ent_search.configure(placeholder_text="🔍 Filtrar...")

        # Ocultar todas las vistas con grid_remove (conservándolas vivas en memoria)
        for v in self.views.values():
            v.grid_remove()

        # Inicializar la vista la primera vez que se visita
        if section_name not in self.views:
            if section_name == "accounts":
                self.views["accounts"] = AccountsView(
                    self.view_container,
                    copy_callback=self.copy_to_clipboard,
                    status_callback=self.set_status,
                    on_count_change=self._update_account_stats
                )
            elif section_name == "characters":
                self.views["characters"] = CharactersView(
                    self.view_container,
                    copy_callback=self.copy_to_clipboard,
                    status_callback=self.set_status,
                    on_count_change=self._update_character_stats
                )
            elif section_name == "favorites":
                self.views["favorites"] = FavoritesView(
                    self.view_container,
                    copy_callback=self.copy_to_clipboard,
                    status_callback=self.set_status
                )
            elif section_name == "otp":
                self.views["otp"] = OTPView(
                    self.view_container,
                    copy_callback=self.copy_to_clipboard,
                    status_callback=self.set_status
                )
            elif section_name == "timers":
                self.views["timers"] = TimersView(
                    self.view_container,
                    status_callback=self.set_status
                )
            elif section_name == "coupons":
                self.views["coupons"] = CouponsView(
                    self.view_container,
                    copy_callback=self.copy_to_clipboard,
                    status_callback=self.set_status
                )
            elif section_name == "settings":
                self.views["settings"] = SettingsView(
                    self.view_container,
                    status_callback=self.set_status
                )

        view = self.views.get(section_name)
        if view:
            # Si entramos a Favoritos, refrescamos rápidamente la lista para reflejar cualquier cambio reciente
            if section_name == "favorites" and hasattr(view, "load_data"):
                view.load_data()
            view.grid(row=0, column=0, sticky="nsew")

        # Re-aplicar filtro si hay búsqueda
        self._on_search_key()

    def _on_search_key(self, event=None):
        query = self.ent_search.get().strip()
        if self.current_section == "accounts" and "accounts" in self.views:
            self.views["accounts"].filter_accounts(query)
        elif self.current_section == "characters" and "characters" in self.views:
            self.views["characters"].filter_characters(query)
        elif self.current_section == "favorites" and "favorites" in self.views:
            self.views["favorites"].filter_favorites(query)

    def _on_click_add_account(self):
        if "accounts" in self.views:
            self.views["accounts"].open_add_dialog()

    def _on_click_add_character(self):
        if "characters" in self.views:
            self.views["characters"].open_add_dialog()

    def copy_to_clipboard(self, text, message="Copiado al portapapeles"):
        if not text:
            return
        self.clipboard_clear()
        self.clipboard_append(str(text))
        self.set_toast(f"✅ {message}")

    def set_status(self, text, is_error=False):
        color = THEME["danger"] if is_error else THEME["text_muted"]
        self.lbl_status.configure(text=text, text_color=color)

    def set_toast(self, text):
        self.lbl_toast.configure(text=text)
        self.after(3000, lambda: self.lbl_toast.configure(text=""))

    def _update_account_stats(self, count):
        self._refresh_sidebar_stats()

    def _update_character_stats(self, count):
        self._refresh_sidebar_stats()

    def _refresh_sidebar_stats(self):
        accs = DBService.get_accounts()
        chars = DBService.get_characters()
        self.lbl_sidebar_stats.configure(text=f"{len(accs)} Cuentas | {len(chars)} PJs")

    def _on_escape(self, event):
        # Regla 9 de AGENTS.md: Escape cierra modales abiertos
        pass


def main():
    app = FlyffDesktopApp()
    app.mainloop()

if __name__ == "__main__":
    main()
