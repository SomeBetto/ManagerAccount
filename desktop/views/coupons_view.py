# desktop/views/coupons_view.py
import customtkinter as ctk
from tkinter import messagebox
from ..theme import THEME
from ..services.db_service import DBService

class CouponsView(ctk.CTkFrame):
    def __init__(self, master, copy_callback, status_callback, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.copy_callback = copy_callback
        self.status_callback = status_callback
        self.coupons = []
        self.cards = []

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()
        self.load_coupons()

    def _build_ui(self):
        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.grid(row=0, column=0, sticky="ew", padx=20, pady=(0, 15))
        top_bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_bar,
            text="🏷️ Cupones y Códigos Promocionales",
            font=ctk.CTkFont(family=THEME["font_family"], size=16, weight="bold"),
            text_color=THEME["primary"]
        ).grid(row=0, column=0, sticky="w")

        btn_add = ctk.CTkButton(
            top_bar,
            text="+ Nuevo Cupón",
            width=130,
            height=32,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            text_color="#000000",
            command=self.open_add_dialog
        )
        btn_add.grid(row=0, column=1, sticky="e")

        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 10))
        self.scroll_frame.grid_columnconfigure(0, weight=1)

    def load_coupons(self):
        for c in self.cards:
            c.destroy()
        self.cards.clear()

        self.coupons = DBService.get_coupons()

        if not self.coupons:
            lbl_empty = ctk.CTkLabel(
                self.scroll_frame,
                text="No hay cupones registrados en la base de datos.",
                font=ctk.CTkFont(size=13, slant="italic"),
                text_color=THEME["text_muted"]
            )
            lbl_empty.pack(pady=40)
            return

        for cp in self.coupons:
            card = ctk.CTkFrame(
                self.scroll_frame,
                fg_color=THEME["bg_card"],
                border_color=THEME["border_card"],
                border_width=1,
                corner_radius=10
            )
            card.pack(fill="x", pady=6)
            card.grid_columnconfigure(1, weight=1)

            # Icono
            ctk.CTkLabel(card, text="🎟️", font=ctk.CTkFont(size=22)).grid(row=0, column=0, rowspan=2, padx=(16, 10), pady=12)

            # Info
            info_frame = ctk.CTkFrame(card, fg_color="transparent")
            info_frame.grid(row=0, column=1, sticky="w", pady=(10, 2))

            code = cp.get('code', '')
            name = cp.get('name', 'Cupón Flyff')
            desc = cp.get('description', '')

            ctk.CTkLabel(
                info_frame,
                text=name,
                font=ctk.CTkFont(family=THEME["font_family"], size=15, weight="bold"),
                text_color=THEME["text_main"]
            ).pack(side="left", padx=(0, 10))

            badge_code = ctk.CTkLabel(
                info_frame,
                text=code,
                fg_color="#1E293B",
                text_color=THEME["primary"],
                font=ctk.CTkFont(family="Consolas", size=13, weight="bold"),
                corner_radius=6,
                padx=8,
                pady=2
            )
            badge_code.pack(side="left")

            if desc:
                lbl_desc = ctk.CTkLabel(
                    card,
                    text=desc,
                    font=ctk.CTkFont(size=12),
                    text_color=THEME["text_muted"]
                )
                lbl_desc.grid(row=1, column=1, sticky="w", pady=(0, 10))

            # Botones
            btn_box = ctk.CTkFrame(card, fg_color="transparent")
            btn_box.grid(row=0, column=2, rowspan=2, padx=16, pady=12)

            btn_copy = ctk.CTkButton(
                btn_box,
                text="Copiar Código 📋",
                width=120,
                height=30,
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color=THEME["primary"],
                hover_color=THEME["primary_hover"],
                text_color="#000000",
                command=lambda c=code: self.copy_callback(c, f"Código {c} copiado")
            )
            btn_copy.pack(side="left", padx=4)

            btn_del = ctk.CTkButton(
                btn_box,
                text="🗑️",
                width=32,
                height=30,
                fg_color=THEME["danger"],
                hover_color=THEME["danger_hover"],
                command=lambda cid=cp.get('id'): self.delete_coupon(cid)
            )
            btn_del.pack(side="left")

            self.cards.append(card)

    def delete_coupon(self, coupon_id):
        if coupon_id:
            DBService.delete_coupon(coupon_id)
            self.status_callback("Cupón eliminado.")
            self.load_coupons()

    def open_add_dialog(self):
        AddCouponDialog(self.winfo_toplevel(), on_add=self._add_coupon)

    def _add_coupon(self, code, name, desc):
        DBService.insert_coupon({'code': code, 'name': name, 'description': desc})
        self.status_callback(f"Cupón '{code}' registrado.")
        self.load_coupons()


class AddCouponDialog(ctk.CTkToplevel):
    def __init__(self, master, on_add):
        super().__init__(master)
        self.title("Nuevo Cupón")
        self.on_add = on_add
        self.geometry("420x340")
        self.resizable(False, False)
        self.configure(fg_color=THEME["bg_content"])
        self.transient(master)
        self.grab_set()

        self.bind("<Escape>", lambda e: self.destroy())
        self._build_ui()

    def _build_ui(self):
        pad_x = 24
        pad_y = 10

        ctk.CTkLabel(
            self,
            text="Registrar Nuevo Cupón",
            font=ctk.CTkFont(family=THEME["font_family"], size=16, weight="bold"),
            text_color=THEME["primary"]
        ).pack(pady=(20, 15))

        ctk.CTkLabel(self, text="Código del Cupón:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=pad_x)
        self.ent_code = ctk.CTkEntry(self, width=370, height=32, placeholder_text="ej. FLYFF2026SPECIAL")
        self.ent_code.pack(padx=pad_x, pady=(4, pad_y))

        ctk.CTkLabel(self, text="Nombre / Recompensa:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=pad_x)
        self.ent_name = ctk.CTkEntry(self, width=370, height=32, placeholder_text="ej. Set de Aprotects x10")
        self.ent_name.pack(padx=pad_x, pady=(4, pad_y))

        ctk.CTkLabel(self, text="Descripción o Expiración (opcional):", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=pad_x)
        self.ent_desc = ctk.CTkEntry(self, width=370, height=32, placeholder_text="ej. Válido hasta fin de mes")
        self.ent_desc.pack(padx=pad_x, pady=(4, 25))

        btn_box = ctk.CTkFrame(self, fg_color="transparent")
        btn_box.pack(fill="x", padx=pad_x)

        ctk.CTkButton(
            btn_box,
            text="Cancelar",
            fg_color="#374151",
            hover_color="#4B5563",
            width=110,
            height=34,
            command=self.destroy
        ).pack(side="left")

        ctk.CTkButton(
            btn_box,
            text="Guardar Cupón",
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            text_color="#000000",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=140,
            height=34,
            command=self._save
        ).pack(side="right")

    def _save(self):
        code = self.ent_code.get().strip()
        if not code:
            messagebox.showwarning("Campo Requerido", "El código del cupón es obligatorio.", parent=self)
            return
        name = self.ent_name.get().strip() or "Cupón Promocional"
        desc = self.ent_desc.get().strip()
        self.on_add(code, name, desc)
        self.destroy()
