# desktop/services/autologin_service.py
import os
import time
import shlex
import ctypes
import subprocess
import threading
from .db_service import DBService

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

class RECT(ctypes.Structure):
    _fields_ = [
        ("left", ctypes.c_long),
        ("top", ctypes.c_long),
        ("right", ctypes.c_long),
        ("bottom", ctypes.c_long)
    ]

INPUT_KEYBOARD = 1
KEYEVENTF_UNICODE = 0x0004
KEYEVENTF_KEYUP = 0x0002

class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", ctypes.c_ushort),
        ("wScan", ctypes.c_ushort),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ctypes.c_void_p)
    ]

class INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("ki", KEYBDINPUT),
        ("dummy", ctypes.c_ubyte * 32)
    ]

class INPUT(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_ulong),
        ("union", INPUT_UNION)
    ]

user32.SendInput.argtypes = [ctypes.c_uint, ctypes.POINTER(INPUT), ctypes.c_int]
user32.SendInput.restype = ctypes.c_uint

def get_flyff_hwnds():
    hwnds = []
    def callback(hwnd, lParam):
        if not user32.IsWindowVisible(hwnd):
            return True
        class_buffer = ctypes.create_unicode_buffer(256)
        user32.GetClassNameW(hwnd, class_buffer, 256)
        class_name = class_buffer.value.lower()
        
        length = user32.GetWindowTextLengthW(hwnd)
        title = ""
        if length > 0:
            buffer = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buffer, length + 1)
            title = buffer.value.lower()
            
        is_manager = (
            "manager" in title or 
            "consolewindowclass" in class_name or 
            "chrome" in class_name or 
            "mozilla" in class_name or 
            "firefox" in class_name or 
            "msedge" in class_name or
            "opera" in class_name or
            "tk" in class_name or
            "customtkinter" in class_name
        )
        match = (
            ("flyff" in title or "neuz" in title or "login" in title or "neuz" in class_name or "flyff" in class_name)
            and not is_manager
        )
        if match:
            hwnds.append(hwnd)
        return True

    user32.EnumWindows(WNDENUMPROC(callback), 0)
    return hwnds

def _send_char(char, up=False):
    flags = KEYEVENTF_UNICODE
    if up:
        flags |= KEYEVENTF_KEYUP
    inp = INPUT()
    inp.type = INPUT_KEYBOARD
    inp.union.ki.wVk = 0
    inp.union.ki.wScan = ord(char)
    inp.union.ki.dwFlags = flags
    inp.union.ki.time = 0
    inp.union.ki.dwExtraInfo = None
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))

def _send_vk(vk_code, up=False):
    flags = 0
    if up:
        flags |= KEYEVENTF_KEYUP
    inp = INPUT()
    inp.type = INPUT_KEYBOARD
    inp.union.ki.wVk = vk_code
    inp.union.ki.wScan = 0
    inp.union.ki.dwFlags = flags
    inp.union.ki.time = 0
    inp.union.ki.dwExtraInfo = None
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))

def _type_string(s, delay=0.03):
    for ch in s:
        _send_char(ch, up=False)
        time.sleep(0.01)
        _send_char(ch, up=True)
        time.sleep(delay)

def execute_autologin_async(email, password, status_callback=None):
    """
    Ejecuta el auto-login en segundo plano.
    status_callback(msg, is_error): función opcional para reportar progreso.
    """
    def _run():
        def update_status(msg, is_error=False):
            if status_callback:
                status_callback(msg, is_error)

        existing_hwnds = get_flyff_hwnds()
        flyff_path = DBService.get_config('flyff_path')
        flyff_params = DBService.get_config('flyff_params', '')

        # 1. Lanzar el ejecutable de Flyff si está configurado
        if flyff_path and os.path.exists(flyff_path):
            try:
                update_status("Lanzando cliente de juego...")
                working_dir = os.path.dirname(flyff_path)
                cmd_args = [flyff_path]
                if flyff_params:
                    try:
                        cmd_args.extend(shlex.split(flyff_params))
                    except Exception:
                        cmd_args.extend(flyff_params.split())
                subprocess.Popen(
                    cmd_args,
                    cwd=working_dir,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                    close_fds=True
                )
            except Exception as e:
                update_status(f"Error al iniciar cliente: {e}", is_error=True)

        # 2. Esperar ventana
        update_status("Buscando ventana de Flyff...")
        hwnd = None
        for _ in range(60):
            current_hwnds = get_flyff_hwnds()
            new_hwnds = [h for h in current_hwnds if h not in existing_hwnds]
            if new_hwnds:
                hwnd = new_hwnds[0]
                break
            time.sleep(0.5)

        if not hwnd:
            current_hwnds = get_flyff_hwnds()
            if current_hwnds:
                hwnd = current_hwnds[0]

        if hwnd:
            try:
                user32.SetProcessDPIAware()
            except Exception:
                pass

            # Bypass focus block
            user32.keybd_event(0x12, 0, 0, 0)
            user32.keybd_event(0x12, 0, 2, 0)

            if user32.IsIconic(hwnd):
                user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            else:
                user32.ShowWindow(hwnd, 5)  # SW_SHOW

            time.sleep(0.2)
            user32.SetForegroundWindow(hwnd)
            user32.BringWindowToTop(hwnd)
            time.sleep(0.2)
            user32.SetActiveWindow(hwnd)
            time.sleep(1.0)

            rect = RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rect))
            cx = (rect.left + rect.right) // 2
            cy = (rect.top + rect.bottom) // 2
            user32.SetCursorPos(cx, cy)
            time.sleep(0.2)
            user32.mouse_event(0x0002, 0, 0, 0, 0)  # LEFTDOWN
            time.sleep(0.08)
            user32.mouse_event(0x0004, 0, 0, 0, 0)  # LEFTUP
            time.sleep(0.4)

        # 3. Esperar la tecla TAB
        update_status("⚠️ En la ventana de juego, presiona la tecla TAB para inyectar credenciales...")
        tab_pressed = False
        for _ in range(1200): # 120s timeout
            if user32.GetAsyncKeyState(0x09) & 0x8000:
                tab_pressed = True
                while user32.GetAsyncKeyState(0x09) & 0x8000:
                    time.sleep(0.05)
                time.sleep(0.25)
                break
            time.sleep(0.1)

        if not tab_pressed:
            update_status("Tiempo agotado esperando tecla TAB.", is_error=True)
            return

        if hwnd:
            user32.SetForegroundWindow(hwnd)
            time.sleep(0.2)

        # 4. Escribir credenciales
        update_status("Escribiendo usuario y contraseña...")
        # Limpiar campo por si hay texto previo
        _send_vk(0x11, False) # Ctrl
        _send_char('a', False)
        _send_char('a', True)
        _send_vk(0x11, True)
        time.sleep(0.05)
        _send_vk(0x08, False) # Backspace
        _send_vk(0x08, True)
        time.sleep(0.1)

        # Escribir email
        _type_string(email, delay=0.02)
        time.sleep(0.15)

        # Tab al campo password
        _send_vk(0x09, False)
        time.sleep(0.05)
        _send_vk(0x09, True)
        time.sleep(0.15)

        # Escribir password
        _type_string(password, delay=0.02)
        time.sleep(0.15)

        # Enter
        _send_vk(0x0D, False)
        time.sleep(0.05)
        _send_vk(0x0D, True)

        update_status("✅ ¡Auto-Login completado con éxito!")

    threading.Thread(target=_run, daemon=True).start()
