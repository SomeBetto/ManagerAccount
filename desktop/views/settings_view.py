# desktop/views/settings_view.py
import sys
import customtkinter as ctk
from tkinter import filedialog, messagebox
from ..theme import THEME
from ..services.db_service import DBService

class SettingsView(ctk.CTkFrame):
    def __init__(self, master, status_callback, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.status_callback = status_callback

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()
        self.load_settings()

    def _build_ui(self):
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.grid(row=0, column=0, sticky="nsew", padx=20, pady=10)
        scroll.grid_columnconfigure(0, weight=1)

        pad_y = 12

        # Título
        ctk.CTkLabel(
            scroll,
            text="⚙️ Configuración del Sistema",
            font=ctk.CTkFont(family=THEME["font_family"], size=18, weight="bold"),
            text_color=THEME["primary"]
        ).pack(anchor="w", pady=(0, 15))

        # Sección 1: Base de Datos Excel
        box_excel = ctk.CTkFrame(scroll, fg_color=THEME["bg_card"], border_color=THEME["border_card"], border_width=1, corner_radius=10)
        box_excel.pack(fill="x", pady=pad_y)

        ctk.CTkLabel(
            box_excel,
            text="📊 Base de Datos Excel (Persistencia)",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=THEME["text_main"]
        ).pack(anchor="w", padx=16, pady=(14, 6))

        ctk.CTkLabel(
            box_excel,
            text="Ruta del archivo Excel (.xlsx) donde se guardan cuentas, personajes y cupones:",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_muted"]
        ).pack(anchor="w", padx=16)

        row_excel = ctk.CTkFrame(box_excel, fg_color="transparent")
        row_excel.pack(fill="x", padx=16, pady=(6, 14))
        row_excel.grid_columnconfigure(0, weight=1)

        self.ent_excel_path = ctk.CTkEntry(row_excel, height=34)
        self.ent_excel_path.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        btn_browse_excel = ctk.CTkButton(
            row_excel,
            text="Examinar...",
            width=100,
            height=34,
            command=self._browse_excel
        )
        btn_browse_excel.grid(row=0, column=1)

        # Botón de backup manual
        btn_backup = ctk.CTkButton(
            box_excel,
            text="Crear Copia de Seguridad Ahora (Backup) 💾",
            fg_color="#2A303C",
            hover_color="#3B4252",
            height=32,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._make_backup
        )
        btn_backup.pack(anchor="w", padx=16, pady=(0, 14))

        # Sección 2: Ejecutable de Flyff (Auto-Login)
        box_game = ctk.CTkFrame(scroll, fg_color=THEME["bg_card"], border_color=THEME["border_card"], border_width=1, corner_radius=10)
        box_game.pack(fill="x", pady=pad_y)

        ctk.CTkLabel(
            box_game,
            text="🎮 Cliente de Flyff y Auto-Login",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=THEME["text_main"]
        ).pack(anchor="w", padx=16, pady=(14, 6))

        ctk.CTkLabel(
            box_game,
            text="Ruta del ejecutable de Flyff (Neuz.exe o Flyff.exe):",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_muted"]
        ).pack(anchor="w", padx=16)

        row_game = ctk.CTkFrame(box_game, fg_color="transparent")
        row_game.pack(fill="x", padx=16, pady=(6, 10))
        row_game.grid_columnconfigure(0, weight=1)

        self.ent_flyff_path = ctk.CTkEntry(row_game, height=34, placeholder_text="C:\\Flyff\\Neuz.exe")
        self.ent_flyff_path.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        btn_browse_game = ctk.CTkButton(
            row_game,
            text="Examinar...",
            width=100,
            height=34,
            command=self._browse_game
        )
        btn_browse_game.grid(row=0, column=1)

        ctk.CTkLabel(
            box_game,
            text="Parámetros de lanzamiento (opcional):",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_muted"]
        ).pack(anchor="w", padx=16)

        self.ent_flyff_params = ctk.CTkEntry(box_game, height=34, placeholder_text="sunkist")
        self.ent_flyff_params.pack(fill="x", padx=16, pady=(4, 14))

        # Botón Guardar Configuración
        btn_save_all = ctk.CTkButton(
            scroll,
            text="Guardar Cambios de Configuración 💾",
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            text_color="#000000",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=38,
            command=self._save_settings
        )
        btn_save_all.pack(fill="x", pady=(10, 20))

    def load_settings(self):
        excel_path = DBService.get_excel_file_path() or ""
        self.ent_excel_path.delete(0, "end")
        self.ent_excel_path.insert(0, excel_path)

        flyff_path = DBService.get_config("flyff_path") or ""
        self.ent_flyff_path.delete(0, "end")
        self.ent_flyff_path.insert(0, flyff_path)

        flyff_params = DBService.get_config("flyff_params") or ""
        self.ent_flyff_params.delete(0, "end")
        self.ent_flyff_params.insert(0, flyff_params)

    def _browse_excel(self):
        filetypes = [("Archivos Excel", "*.xlsx"), ("Todos los archivos", "*.*")]
        path = filedialog.askopenfilename(title="Seleccionar archivo Excel", filetypes=filetypes)
        if path:
            self.ent_excel_path.delete(0, "end")
            self.ent_excel_path.insert(0, path)

    def _browse_game(self):
        filetypes = [("Ejecutables", "*.exe"), ("Todos los archivos", "*.*")]
        path = filedialog.askopenfilename(title="Seleccionar ejecutable de Flyff", filetypes=filetypes)
        if path:
            self.ent_flyff_path.delete(0, "end")
            self.ent_flyff_path.insert(0, path)

    def _save_settings(self):
        new_excel = self.ent_excel_path.get().strip()
        new_flyff = self.ent_flyff_path.get().strip()
        new_params = self.ent_flyff_params.get().strip()

        if new_excel:
            DBService.set_excel_file_path(new_excel)

        DBService.set_config({
            "flyff_path": new_flyff,
            "flyff_params": new_params
        })

        self.status_callback("Configuración guardada correctamente.")
        messagebox.showinfo("Configuración", "Los ajustes se han guardado con éxito.", parent=self.winfo_toplevel())

    def _make_backup(self):
        try:
            backup_file = DBService.create_backup()
            self.status_callback(f"Backup creado: {backup_file}")
            messagebox.showinfo("Copia de Seguridad", f"Copia de seguridad generada con éxito:\n\n{backup_file}", parent=self.winfo_toplevel())
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo crear la copia de seguridad:\n{e}", parent=self.winfo_toplevel())
