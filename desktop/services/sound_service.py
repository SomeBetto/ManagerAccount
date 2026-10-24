# desktop/services/sound_service.py
import threading
import time

def play_alarm_sound():
    """
    Emula el sintetizador de audio bi-tono de la Web Audio API
    utilizando la API nativa de Windows (winsound.Beep) en un hilo independiente
    para no bloquear la interfaz gráfica.
    """
    def _beep_thread():
        try:
            import winsound
            # Patrón bi-tono electrónico estilo radar/respawn Flyff
            frequencies = [880, 1174, 880, 1174]
            durations = [120, 160, 120, 250]
            for freq, dur in zip(frequencies, durations):
                winsound.Beep(freq, dur)
                time.sleep(0.04)
        except Exception:
            pass

    threading.Thread(target=_beep_thread, daemon=True).start()
