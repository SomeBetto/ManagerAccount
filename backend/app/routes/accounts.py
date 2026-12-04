from flask import Blueprint, request, jsonify
from app.excel_db import ExcelDB

bp = Blueprint('accounts', __name__, url_prefix='/api/accounts')

@bp.route('', methods=['POST'])
def create_account():
    data = request.json
    try:
        new_account = {
            'email': data['email'],
            'password': data['password'],
            'pin': data.get('pin'),
            'otp_token': data.get('otp_token'),
            'totp_secret': data.get('totp_secret')
        }
        inserted = ExcelDB.insert('accounts', new_account)
        return jsonify(inserted), 201
    except Exception as e:
        from flask import current_app
        current_app.logger.error(str(e), exc_info=True)
        return jsonify({'error': str(e)}), 400

@bp.route('', methods=['GET'])
def get_accounts():
    try:
        accounts = ExcelDB.get_all('accounts')
        return jsonify(accounts)
    except Exception as e:
        from flask import current_app
        current_app.logger.error(str(e), exc_info=True)
        return jsonify({'error': str(e)}), 400

@bp.route('/<int:id>', methods=['PUT'])
def update_account(id):
    data = request.json
    try:
        account = ExcelDB.get_by_id('accounts', id)
        if not account:
            return jsonify({'error': 'Not found'}), 404
            
        update_data = {}
        if 'email' in data: update_data['email'] = data['email']
        if 'password' in data: update_data['password'] = data['password']
        if 'pin' in data: update_data['pin'] = data['pin']
        if 'otp_token' in data: update_data['otp_token'] = data['otp_token']
        if 'totp_secret' in data: update_data['totp_secret'] = data['totp_secret']
        
        updated = ExcelDB.update('accounts', id, update_data)
        return jsonify(updated)
    except Exception as e:
        from flask import current_app
        current_app.logger.error(str(e), exc_info=True)
        return jsonify({'error': str(e)}), 400

@bp.route('/<int:id>', methods=['DELETE'])
def delete_account(id):
    try:
        success = ExcelDB.delete('accounts', id)
        if success:
            # Optionally cascade delete related characters? Let's keep it simple for now as per old logic.
            return jsonify({'message': 'Account deleted successfully'})
        return jsonify({'error': 'Not found'}), 404
    except Exception as e:
        from flask import current_app
        current_app.logger.error(str(e), exc_info=True)
        return jsonify({'error': str(e)}), 400

@bp.route('/sharing', methods=['GET'])
def get_account_sharing():
    try:
        sharing = ExcelDB.get_all('account_sharing')
        return jsonify(sharing)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@bp.route('/<int:acc_id>/sharing', methods=['POST'])
def save_account_sharing(acc_id):
    try:
        data = request.json or {}
        all_s = ExcelDB.get_all('account_sharing')
        existing = [s for s in all_s if str(s.get('account_id')) == str(acc_id)]
        
        save_data = {
            'account_id': acc_id,
            'status': data.get('status', 'Personal'),
            'borrowed_to': data.get('borrowed_to', ''),
            'notes': data.get('notes', ''),
            'tags': data.get('tags', '')
        }

        if existing:
            updated = ExcelDB.update('account_sharing', existing[0]['id'], save_data)
            return jsonify(updated)
        else:
            inserted = ExcelDB.insert('account_sharing', save_data)
            return jsonify(inserted), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@bp.route('/batch-totp', methods=['POST'])
def batch_update_totp():
    data = request.json or {}
    updates = data.get('updates', [])
    if not updates:
        return jsonify({'message': 'No updates provided'})
    try:
        updated_count = 0
        for u in updates:
            acc_id = u.get('id')
            secret = u.get('totp_secret')
            if acc_id and secret:
                account = ExcelDB.get_by_id('accounts', int(acc_id))
                if account:
                    ExcelDB.update('accounts', int(acc_id), {'totp_secret': secret})
                    updated_count += 1
        return jsonify({'message': f'Migrated {updated_count} accounts'})
    except Exception as e:
        from flask import current_app
        current_app.logger.error(str(e), exc_info=True)
        return jsonify({'error': str(e)}), 400

@bp.route('/batch-delete', methods=['POST'])
def batch_delete_accounts():
    data = request.json
    ids = data.get('ids', [])
    if not ids:
        return jsonify({'error': 'No IDs provided'}), 400
    try:
        count = 0
        for i in ids:
            if ExcelDB.delete('accounts', int(i)):

                count += 1
        return jsonify({'message': f'Deleted {count} accounts'})
    except Exception as e:
        from flask import current_app
        current_app.logger.error(str(e), exc_info=True)
        return jsonify({'error': str(e)}), 400

@bp.route('/launch', methods=['POST'])
def launch_accounts():
    import os
    import subprocess
    import shlex
    from app.excel_db import get_config_key
    
    data = request.json or {}
    ids = data.get('ids', [])
    if not ids:
        return jsonify({'error': 'No se seleccionaron cuentas.'}), 400
        
    flyff_path = get_config_key('flyff_path')
    if not flyff_path or not os.path.exists(flyff_path):
        return jsonify({'error': 'La ruta del ejecutable de Flyff no está configurada o no existe. Por favor, configúrala en Ajustes.'}), 400
        
    flyff_params = get_config_key('flyff_params') or ''
    
    cmd_args = [flyff_path]
    if flyff_params:
        try:
            cmd_args.extend(shlex.split(flyff_params))
        except Exception:
            cmd_args.extend(flyff_params.split())
            
    launched_count = 0
    errors = []
    
    working_dir = os.path.dirname(flyff_path)
    
    for account_id in ids:
        try:
            # Popen with cwd is critical for resources loading in Flyff.
            # Using subprocess.Popen allows running independent background client instances.
            subprocess.Popen(
                cmd_args,
                cwd=working_dir,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
                close_fds=True
            )
            launched_count += 1
        except OSError as e:
            if getattr(e, 'winerror', None) == 740 and os.name == 'nt':
                import ctypes
                res = ctypes.windll.shell32.ShellExecuteW(None, "runas", flyff_path, flyff_params or None, working_dir, 1)
                if res > 32:
                    launched_count += 1
                    continue
            from flask import current_app
            current_app.logger.error(f"Error lanzando Flyff para la cuenta {account_id}: {e}", exc_info=True)
            errors.append(f"Cuenta {account_id}: {str(e)}")
        except Exception as e:
            from flask import current_app
            current_app.logger.error(f"Error lanzando Flyff para la cuenta {account_id}: {e}", exc_info=True)
            errors.append(f"Cuenta {account_id}: {str(e)}")
            
    if errors and launched_count == 0:
        return jsonify({'error': 'No se pudo iniciar ningún cliente.', 'details': errors}), 500
        
    return jsonify({
        'message': f'Iniciadas {launched_count} instancias de Flyff con éxito.',
        'launched': launched_count,
        'errors': errors
    }), 200
