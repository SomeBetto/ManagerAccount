# run_desktop_webview.py
"""
Lanzador de la Aplicación de Escritorio Nativa (WebView2 / pywebview)
Manager Account - Flyff
"""
import os
import sys
import time
import socket
import threading
import ctypes

# Asegurar rutas
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(ROOT_DIR, 'backend')

for p in [ROOT_DIR, BACKEND_DIR]:
    if p not in sys.path:
        sys.path.insert(0, p)

def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', port)) == 0

def start_flask_server():
    from app import create_app
    app = create_app()
    # Ejecutar en segundo plano sin recargador
    app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)

def main():
    # 1. Habilitar DPI Awareness para nitidez en pantallas de alta resolución
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

    # 2. Iniciar servidor Flask si no está ya activo
    if not is_port_in_use(5000):
        server_thread = threading.Thread(target=start_flask_server, daemon=True)
        server_thread.start()
        # Esperar hasta que responda el puerto
        for _ in range(30):
            if is_port_in_use(5000):
                break
            time.sleep(0.1)

    # 3. Iniciar ventana nativa de escritorio con pywebview
    import webview

    ico_path = os.path.join(ROOT_DIR, "frontend", "flyff.ico")
    icon_arg = ico_path if os.path.exists(ico_path) else None

    window = webview.create_window(
        title='Flyff Account Manager',
        url='http://127.0.0.1:5000',
        width=1280,
        height=820,
        min_size=(980, 640),
        background_color='#0B0D11'
    )

    # Iniciar ciclo de eventos de escritorio (usa Edge Chromium / WebView2 nativo de Windows)
    webview.start(private_mode=False, gui='edgechromium')

if __name__ == '__main__':
    main()
