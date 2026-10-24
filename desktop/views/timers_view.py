# desktop/views/timers_view.py
import time
import json
import os
import customtkinter as ctk
from tkinter import messagebox
from ..theme import THEME
from ..services.sound_service import play_alarm_sound

CONFIG_TIMERS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "timers_data.json")

class TimerCard(ctk.CTkFrame):
    def __init__(self, master, timer_data, on_update, on_delete, **kwargs):
        super().__init__(
            master,
            fg_color=THEME["bg_card"],
            border_color=THEME["border_card"],
            border_width=1,
            corner_radius=10,
            **kwargs
        )
        self.data = timer_data
        self.on_update = on_update
        self.on_delete = on_delete
        self.alarm_triggered = False

        self.grid_columnconfigure(1, weight=1)
        self._build_ui()

    def _build_ui(self):
        title = self.data.get('title', 'Contador')
        notes = self.data.get('notes', '')

        # Icono / Badge
        ctk.CTkLabel(
            self,
            text="⏱️",
            font=ctk.CTkFont(size=22)
        ).grid(row=0, column=0, rowspan=2, padx=(16, 10), pady=12)

        # Info del Contador
        info_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_frame.grid(row=0, column=1, sticky="w", pady=(10, 2))

        ctk.CTkLabel(
            info_frame,
            text=title,
            font=ctk.CTkFont(family=THEME["font_family"], size=15, weight="bold"),
            text_color=THEME["text_main"]
        ).pack(side="left", padx=(0, 10))

        if notes:
            ctk.CTkLabel(
                info_frame,
                text=f"({notes})",
                font=ctk.CTkFont(size=12, slant="italic"),
                text_color=THEME["text_muted"]
            ).pack(side="left")

        # Fila inferior con barra de progreso
        self.progress_bar = ctk.CTkProgressBar(
            self,
            height=6,
            progress_color=THEME["primary"],
            fg_color="#1E2330"
        )
        self.progress_bar.grid(row=1, column=1, sticky="ew", padx=(0, 20), pady=(0, 10))

        # Tiempo restante en grande
        self.lbl_time = ctk.CTkLabel(
            self,
            text="00:00:00",
            font=ctk.CTkFont(family="Consolas", size=20, weight="bold"),
            text_color=THEME["primary"]
        )
        self.lbl_time.grid(row=0, column=2, rowspan=2, padx=16, pady=12)

        # Botones de Control (Reiniciar, Eliminar)
        btn_box = ctk.CTkFrame(self, fg_color="transparent")
        btn_box.grid(row=0, column=3, rowspan=2, padx=(0, 16), pady=12)

        btn_reset = ctk.CTkButton(
            btn_box,
            text="Reiniciar 🔄",
            width=90,
            height=30,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#2A303C",
            hover_color="#3B4252",
            command=self.reset_timer
        )
        btn_reset.pack(side="left", padx=4)

        btn_del = ctk.CTkButton(
            btn_box,
            text="🗑️",
            width=32,
            height=30,
            fg_color=THEME["danger"],
            hover_color=THEME["danger_hover"],
            command=lambda: self.on_delete(self.data.get('id'))
        )
        btn_del.pack(side="left")

    def reset_timer(self):
        duration = self.data.get('duration_seconds', 3600)
        self.data['target_timestamp'] = time.time() + duration
        self.alarm_triggered = False
        self.on_update()

    def update_tick(self):
        target = self.data.get('target_timestamp', 0)
        duration = self.data.get('duration_seconds', 3600)
        remaining = int(target - time.time())

        if remaining <= 0:
            self.lbl_time.configure(text="¡RESPAWN!", text_color=THEME["danger"])
            self.progress_bar.set(0.0)
            if not self.alarm_triggered:
                self.alarm_triggered = True
                play_alarm_sound()
        else:
            hours = remaining // 3600
            mins = (remaining % 3600) // 60
            secs = remaining % 60
            self.lbl_time.configure(
                text=f"{hours:02d}:{mins:02d}:{secs:02d}",
                text_color=THEME["primary"]
            )
            ratio = max(0.0, min(1.0, remaining / duration))
            self.progress_bar.set(ratio)


class TimersView(ctk.CTkFrame):
    def __init__(self, master, status_callback, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.status_callback = status_callback
        self.timers = []
        self.cards = []

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._load_timers_from_file()
        self._build_ui()
        self._start_timer_loop()

    def _build_ui(self):
        # Cabecera con botón de agregar contador
        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.grid(row=0, column=0, sticky="ew", padx=20, pady=(0, 15))
        top_bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_bar,
            text="⏱️ Contadores de Respawn y Jefes",
            font=ctk.CTkFont(family=THEME["font_family"], size=16, weight="bold"),
            text_color=THEME["primary"]
        ).grid(row=0, column=0, sticky="w")

        btn_add = ctk.CTkButton(
            top_bar,
            text="+ Nuevo Contador",
            width=140,
            height=32,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            text_color="#000000",
            command=self.open_add_dialog
        )
        btn_add.grid(row=0, column=1, sticky="e")

        # Scroll de contadores
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 10))
        self.scroll_frame.grid_columnconfigure(0, weight=1)

        self.render_cards()

    def _load_timers_from_file(self):
        if os.path.exists(CONFIG_TIMERS_FILE):
            try:
                with open(CONFIG_TIMERS_FILE, 'r', encoding='utf-8') as f:
                    self.timers = json.load(f)
            except Exception:
                self.timers = []
        else:
            # Contadores predeterminados de Flyff
            self.timers = [
                {
                    "id": "1",
                    "title": "Clockworks",
                    "notes": "Boss de Guild",
                    "duration_seconds": 3600,
                    "target_timestamp": time.time() + 3600
                },
                {
                    "id": "2",
                    "title": "Red Meteonyker",
                    "notes": "Respawn cada 2 horas",
                    "duration_seconds": 7200,
                    "target_timestamp": time.time() + 7200
                }
            ]
            self._save_timers()

    def _save_timers(self):
        try:
            with open(CONFIG_TIMERS_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.timers, f, indent=4)
        except Exception:
            pass

    def render_cards(self):
        for c in self.cards:
            c.destroy()
        self.cards.clear()

        if not self.timers:
            lbl_empty = ctk.CTkLabel(
                self.scroll_frame,
                text="No hay Contadores activos.\nHaz clic en '+ Nuevo Contador' para programar una alarma de respawn.",
                font=ctk.CTkFont(size=13, slant="italic"),
                text_color=THEME["text_muted"]
            )
            lbl_empty.pack(pady=40)
            return

        for t in self.timers:
            card = TimerCard(
                self.scroll_frame,
                timer_data=t,
                on_update=self._save_timers,
                on_delete=self.delete_timer
            )
            card.pack(fill="x", pady=6)
            self.cards.append(card)

    def delete_timer(self, timer_id):
        self.timers = [t for t in self.timers if t.get('id') != timer_id]
        self._save_timers()
        self.render_cards()

    def open_add_dialog(self):
        AddTimerDialog(self.winfo_toplevel(), on_add=self._add_timer)

    def _add_timer(self, title, notes, minutes):
        new_id = str(int(time.time()))
        duration = minutes * 60
        new_timer = {
            "id": new_id,
            "title": title,
            "notes": notes,
            "duration_seconds": duration,
            "target_timestamp": time.time() + duration
        }
        self.timers.append(new_timer)
        self._save_timers()
        self.render_cards()
        self.status_callback(f"Contador '{title}' añadido para {minutes} min.")

    def _start_timer_loop(self):
        for c in self.cards:
            try:
                c.update_tick()
            except Exception:
                pass
        self.after(1000, self._start_timer_loop)


class AddTimerDialog(ctk.CTkToplevel):
    def __init__(self, master, on_add):
        super().__init__(master)
        self.title("Nuevo Contador")
        self.on_add = on_add
        self.geometry("420x360")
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
            text="Crear Contador de Respawn",
            font=ctk.CTkFont(family=THEME["font_family"], size=16, weight="bold"),
            text_color=THEME["primary"]
        ).pack(pady=(20, 15))

        ctk.CTkLabel(self, text="Nombre del Boss / Evento:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=pad_x)
        self.ent_title = ctk.CTkEntry(self, width=370, height=32, placeholder_text="ej. Meteonyker, Secret Room")
        self.ent_title.pack(padx=pad_x, pady=(4, pad_y))

        ctk.CTkLabel(self, text="Notas / Canal (opcional):", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=pad_x)
        self.ent_notes = ctk.CTkEntry(self, width=370, height=32, placeholder_text="ej. Canal 1, Spawn Norte")
        self.ent_notes.pack(padx=pad_x, pady=(4, pad_y))

        ctk.CTkLabel(self, text="Tiempo de Respawn (Minutos):", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=pad_x)
        self.ent_mins = ctk.CTkEntry(self, width=370, height=32, placeholder_text="ej. 60")
        self.ent_mins.insert(0, "60")
        self.ent_mins.pack(padx=pad_x, pady=(4, 25))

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
            text="Crear Contador",
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            text_color="#000000",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=140,
            height=34,
            command=self._save
        ).pack(side="right")

    def _save(self):
        title = self.ent_title.get().strip()
        if not title:
            messagebox.showwarning("Campo Requerido", "El nombre del contador es obligatorio.", parent=self)
            return
        try:
            mins = int(self.ent_mins.get().strip())
        except ValueError:
            mins = 60

        self.on_add(title, self.ent_notes.get().strip(), mins)
        self.destroy()
