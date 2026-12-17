# Serie «Una función, un instrumento» — SPEC (interno)

Aprobada por Francisco 2026-12-15 («Saquemos una serie de estás»).
Referencia interna únicamente: reel https://www.instagram.com/reel/Dg5ZA9atN_u/
(funciones a trozos que se escuchan como música). Sin leyenda de crédito
pública; funciones, melodías y síntesis propias, sin copiar al autor.

Distinta de `ecuaciones-que-suenan` (17 may 2027, varias ecuaciones en una
pieza) y `acordes-que-se-ven` (17 may 2027): aquí **una familia de función
por vídeo actúa como instrumento** sobre una base rítmica propia mínima.

## Molde común (7 vídeos, 45 s, 1080×1920, 30 fps, marca Reox Lab)

- Gancho 0–3 s: la función suena antes de explicarse; pregunta con promesa
  («¿Cuántas notas esconde una exponencial?»).
- Fórmula grande en pantalla; el término que suena se ilumina en dorado
  sincronizado con el audio; gráfica trazándose en movimiento.
- Una cifra medida por plano: frecuencia en Hz, nota y BPM reales de la
  síntesis (verificados por FFT del WAV final, no solo por fórmula).
- Fragmento de código breve a mitad (1–6 líneas), archivo completo en repo.
- Síntesis propia por código en Magi (Python/NumPy/SciPy), −14 LUFS,
  música = la propia función (sin tema CC0 encima que la tape; si lleva
  base, es de la misma familia). Tarjeta de suscripción solo al final.
- 5 redes sincronizadas 19:00 CST + TikTok en tanda; textos por aprobar.

## Los 7

| # | Fecha 19:00 CST | Slug | Función → instrumento | Cifra a medir |
|---|---|---|---|---|
| 1/7 | mar 18 may 2027 09:00 | exponencial-bombo | y=e^(−t/τ)·sen(2πft): envolvente exponencial = golpe de bombo, τ manda en el decay | f inicial 55 Hz (La1), τ=0,12 s, caída a −20 dB en ms medidos |
| 2/7 | mar 18 may 2027 13:00 | seno-agudo | y=sen(2πft) con f barriendo por octavas: el seno puro como silbido/flauta | barrido 220→1760 Hz (3 octavas), sin armónicos: THD medido |
| 3/7 | mar 18 may 2027 16:00 | fraccionaria-arpegio | y={x} parte fraccionaria: diente de sierra cuantizada a escala propia = arpegio | 8 notas, frecuencias exactas de la escala (Hz por nota) |
| 4/7 | mar 18 may 2027 19:00 | escalon-bajo | y=⌊x⌋ función escalón: cada peldaño sube un semitono, bajo por pasos | peldaños de 0,25 s a 120 BPM, salto ×2^(1/12) verificado |
| 5/7 | mié 19 may 2027 09:00 | gaussiana-campana | y=e^(−(x−μ)²/2σ²): pulso gaussiano = campana, σ manda en el brillo | σ=5 ms vs 20 ms, ancho de banda medido por FFT |
| 6/7 | mié 19 may 2027 13:00 | logaritmo-glide | y=ln(x): la altura crece logarítmicamente, glissando que se frena | de 110 a 880 Hz, mitad del recorrido en el primer 12,5 % del tiempo |
| 7/7 | mié 19 may 2027 19:00 | tangente-climax | y=tan(x) cerca de π/2: la asíntota dispara la altura = clímax de la serie | acercamiento a π/2, frecuencia final medida y corte antes del infinito |

Cierre de serie (7/7): montaje de las 7 firmas sonoras en 7 s + pregunta
«¿Qué función falta?». Palabra clave opcional para automatización de
comentarios en la tarjeta final.

## Construcción (cuando toque, no ahora)

Un repo por vídeo (Gitea privado + GitHub público, dev), tests de la
síntesis (frecuencia por FFT dentro de ±1 Hz de la teórica), render en
Magi, verificación de fotogramas y de audio antes de crons.
