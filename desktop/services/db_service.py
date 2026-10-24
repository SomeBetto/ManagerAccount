# desktop/services/db_service.py
import os
import sys

# Asegurar que la carpeta backend esté en sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKEND_DIR = os.path.join(BASE_DIR, 'backend')
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.excel_db import ExcelDB, get_config_key, set_config_keys, set_excel_path, get_excel_path

class DBService:
    @staticmethod
    def init():
        try:
            ExcelDB.init_db()
            ExcelDB.check_and_run_auto_backup()
        except Exception as e:
            print(f"[DBService] Error al inicializar ExcelDB: {e}")

    # --- CUENTAS ---
    @staticmethod
    def get_accounts():
        try:
            accounts = ExcelDB.get_all('accounts')
            # Asegurar id entero
            for acc in accounts:
                try:
                    acc['id'] = int(acc.get('id', 0))
                except (ValueError, TypeError):
                    pass
            return accounts
        except Exception as e:
            print(f"[DBService] Error en get_accounts: {e}")
            return []

    @staticmethod
    def get_account(acc_id):
        return ExcelDB.get_by_id('accounts', int(acc_id))

    @staticmethod
    def insert_account(data):
        return ExcelDB.insert('accounts', data)

    @staticmethod
    def update_account(acc_id, data):
        return ExcelDB.update('accounts', int(acc_id), data)

    @staticmethod
    def delete_account(acc_id):
        return ExcelDB.delete('accounts', int(acc_id))

    # --- PERSONAJES ---
    @staticmethod
    def get_characters():
        try:
            chars = ExcelDB.get_all('characters')
            for c in chars:
                try:
                    c['id'] = int(c.get('id', 0))
                except (ValueError, TypeError):
                    pass
                try:
                    c['account_id'] = int(c.get('account_id', 0)) if c.get('account_id') else None
                except (ValueError, TypeError):
                    pass
            return chars
        except Exception as e:
            print(f"[DBService] Error en get_characters: {e}")
            return []

    @staticmethod
    def insert_character(data):
        return ExcelDB.insert('characters', data)

    @staticmethod
    def update_character(char_id, data):
        return ExcelDB.update('characters', int(char_id), data)

    @staticmethod
    def delete_character(char_id):
        return ExcelDB.delete('characters', int(char_id))

    @staticmethod
    def toggle_favorite_character(char_id):
        char = ExcelDB.get_by_id('characters', int(char_id))
        if not char:
            return None
        current_fav = str(char.get('is_favorite', '')).lower() in ['true', '1', 'si', 'yes']
        new_fav = 0 if current_fav else 1
        return ExcelDB.update('characters', int(char_id), {'is_favorite': new_fav})

    # --- CUPONES ---
    @staticmethod
    def get_coupons():
        try:
            return ExcelDB.get_all('coupons')
        except Exception:
            return []

    @staticmethod
    def insert_coupon(data):
        return ExcelDB.insert('coupons', data)

    @staticmethod
    def delete_coupon(coupon_id):
        return ExcelDB.delete('coupons', int(coupon_id))

    # --- CONFIGURACIÓN & BACKUPS ---
    @staticmethod
    def get_config(key, default=None):
        val = get_config_key(key)
        return val if val is not None else default

    @staticmethod
    def set_config(data_dict):
        set_config_keys(data_dict)

    @staticmethod
    def get_excel_file_path():
        return get_excel_path()

    @staticmethod
    def set_excel_file_path(path):
        set_excel_path(path)

    @staticmethod
    def create_backup():
        return ExcelDB.create_backup()
