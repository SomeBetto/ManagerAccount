# run_desktop.py
"""
Lanzador de la Aplicación de Escritorio CustomTkinter para Manager Account - Flyff
"""
import os
import sys

# Asegurar rutas
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from desktop.main import main

if __name__ == '__main__':
    main()
