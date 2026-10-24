# desktop/services/totp_service.py
import time
import base64
import hmac
import hashlib
import struct

def generate_totp(secret: str, digits: int = 6, period: int = 30) -> str:
    """
    Genera un código TOTP de 6 dígitos según el estándar RFC 6238 (HMAC-SHA1).
    Limpia automáticamente espacios y añade el padding Base32 requerido.
    """
    if not secret:
        return "------"
    
    try:
        cleaned = str(secret).strip().replace(" ", "").upper()
        # Ajustar padding Base32 (longitud múltiplo de 8)
        padding_needed = (8 - len(cleaned) % 8) % 8
        cleaned += "=" * padding_needed
        
        key = base64.b32decode(cleaned, casefold=True)
        counter = int(time.time() // period)
        counter_bytes = struct.pack(">Q", counter)
        
        digest = hmac.new(key, counter_bytes, hashlib.sha1).digest()
        offset = digest[-1] & 0x0F
        code = struct.unpack(">I", digest[offset:offset + 4])[0] & 0x7FFFFFFF
        return str(code % (10 ** digits)).zfill(digits)
    except Exception:
        return "ERROR!"

def get_remaining_seconds(period: int = 30) -> int:
    """Retorna los segundos restantes del intervalo actual de 30s."""
    return period - int(time.time() % period)

def get_progress_ratio(period: int = 30) -> float:
    """Retorna un valor de 0.0 a 1.0 representando el tiempo restante en el ciclo actual."""
    rem = get_remaining_seconds(period)
    return max(0.0, min(1.0, rem / period))
