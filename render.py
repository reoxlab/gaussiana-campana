"""Renderiza el vídeo, la portada y los fotogramas de control."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'src'))
import modelo, motor

def main():
    """Construye el modelo, verifica sus pruebas y renderiza."""
    m = modelo.construir()
    fallos = [n for n, ok in m['pruebas'] if not ok]
    assert not fallos, fallos
    motor.renderizar(m, 'video/gaussiana-campana-9x16-v100.mp4', 'video/gaussiana-campana-portada.png')
    motor.fotogramas_control(m, 'video/control')
    Path('metricas.json').write_text(json.dumps(m['metricas'], indent=2, ensure_ascii=False, default=str))
    print(m['metricas'])

if __name__ == '__main__':
    main()
