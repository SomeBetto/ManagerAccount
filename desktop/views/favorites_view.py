# desktop/views/favorites_view.py
import customtkinter as ctk
from tkinter import messagebox
from ..theme import THEME
from ..services.db_service import DBService
from .characters_view import CharacterCard, CharacterDialog

class FavoritesView(ctk.CTkFrame):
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
            text="Cargando favoritos...",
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
        all_chars = DBService.get_characters()
        self.characters = [
            c for c in all_chars
            if str(c.get('is_favorite', '')).lower() in ['true', '1', 'si', 'yes']
        ]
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

    def filter_favorites(self, query):
        self.search_query = query.strip().lower()
        self.current_page = 0
        self.render_cards()

    def _prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.render_cards()

    def _next_page(self):
        filtered = self._get_filtered_favorites()
        total_pages = max(1, (len(filtered) + self.page_size - 1) // self.page_size)
        if self.current_page < total_pages - 1:
            self.current_page += 1
            self.render_cards()

    def _get_filtered_favorites(self):
        filtered = [
            c for c in self.characters
            if not self.search_query or
            self.search_query in str(c.get('name', '')).lower() or
            self.search_query in str(c.get('class_name', '')).lower() or
            self.search_query in str(c.get('level', '')).lower()
        ]

        def sort_key(c):
            try:
                lvl = int(c.get('level', 0))
            except Exception:
                lvl = 0
            return lvl

        filtered.sort(key=sort_key, reverse=True)
        return filtered

    def render_cards(self):
        for card in self.cards:
            card.destroy()
        self.cards.clear()

        filtered = self._get_filtered_favorites()
        total_items = len(filtered)
        total_pages = max(1, (total_items + self.page_size - 1) // self.page_size)

        if self.current_page >= total_pages:
            self.current_page = max(0, total_pages - 1)

        start_idx = self.current_page * self.page_size
        end_idx = min(start_idx + self.page_size, total_items)
        page_items = filtered[start_idx:end_idx]

        self.lbl_counter.configure(
            text=f"⭐ Mostrando {start_idx + 1}-{end_idx} de {total_items} favoritos (Total: {len(self.characters)})" if total_items > 0 else "⭐ No tienes personajes marcados como favoritos"
        )
        self.lbl_page_info.configure(text=f"Pág {self.current_page + 1} / {total_pages}")
        self.btn_prev.configure(state="normal" if self.current_page > 0 else "disabled")
        self.btn_next.configure(state="normal" if self.current_page < total_pages - 1 else "disabled")

        if not page_items:
            lbl_empty = ctk.CTkLabel(
                self.scroll_frame,
                text="No hay personajes favoritos aquí.\nPuedes marcar cualquier personaje con la estrella (⭐) en la sección 'Personajes'.",
                font=ctk.CTkFont(family=THEME["font_family"], size=14, slant="italic"),
                text_color=THEME["text_muted"]
            )
            lbl_empty.pack(pady=40)
            return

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
        self.status_callback("Favorito actualizado.")
        self.load_data()

    def open_edit_dialog(self, character):
        CharacterDialog(self.winfo_toplevel(), title=f"Editar Personaje: {character.get('name')}", character=character, accounts=self.accounts, on_save=self._on_saved)

    def _on_saved(self, char_data, is_edit, char_id=None):
        if is_edit:
            DBService.update_character(char_id, char_data)
            self.status_callback("Personaje actualizado.")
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
