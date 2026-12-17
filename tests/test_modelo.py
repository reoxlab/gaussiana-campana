"""Pruebas del modelo: cifras medidas y audio de 45 s."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))
import modelo

def test_pruebas_del_modelo():
    """Todas las pruebas internas del modelo pasan."""
    m = modelo.construir()
    for nombre, ok in m['pruebas']:
        assert ok, nombre

def test_audio_45s():
    """El audio sintetizado dura exactamente 45,0 s a 48 kHz."""
    m = modelo.construir()
    assert len(m['audio']) == 45 * 48000
