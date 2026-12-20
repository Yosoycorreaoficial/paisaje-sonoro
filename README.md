# Paisaje sonoro situado

Prototipo de **recorrido sonoro caminable**: el audio cambia según dónde estás en el territorio. Un motor en Python convierte los atributos de cada lugar en parámetros musicales, y una página web sintetiza el sonido en tiempo real a partir de tu posición (GPS o mapa simulado).

> **Estado:** prototipo alfa. Es una rama experimental de [EscenariosColectivos](../README.md): reutiliza la idea de nodos territoriales con atributos, pero sin auditoría ni veredictos. Es una prueba de concepto, sin evaluar con usuarios.

## Cómo funciona

```text
datos/ruta_ejemplo.json ──► motor/escena.py ──► web/ruta.geojson ──► web/index.html
   (zonas y atributos)      (valida y traduce)   (parámetros de audio)  (mapa + Web Audio)
```

Cada **zona** es un círculo en el mapa con tres atributos entre 0 y 1. El motor los traduce a sonido:

| Atributo | Qué expresa del lugar | Efecto en el sonido |
| --- | --- | --- |
| `memoria` | Cuánta memoria guarda el sitio | Profundidad del eco |
| `actividad` | Ritmo e intensidad del lugar | Velocidad y fuerza del pulso |
| `apertura` | Sensación de espacio abierto | Nota (escala pentatónica) y brillo del timbre |
| `silencio` | Zona de pausa (opcional) | Atenúa todo hasta callar en su centro |

**Reglas de composición** (en `reglas` del JSON):

- `volumen_maestro` (0 a 1): volumen general.
- `max_capas` (1 a 8): cuántas capas pueden sonar a la vez; suenan las más cercanas.
- Cada capa gana volumen al acercarte al centro de su zona y se desvanece hacia el borde.
- El paneo estéreo sigue la posición este-oeste de la zona respecto a ti (no usa la brújula).

El sonido se **sintetiza** con osciladores: no hay archivos de audio ni grabaciones, así que no hay derechos que gestionar en esta etapa.

## Inicio rápido

Requiere Python 3.10 o superior. El motor no tiene dependencias.

```bash
# 1. Generar el GeoJSON de audio (ya se incluye uno de ejemplo)
python -m motor.escena datos/ruta_ejemplo.json -o web/ruta.geojson

# 2. Servir la página (fetch no funciona desde file://)
cd web
python -m http.server 8000
```

Abre `http://localhost:8000`, pulsa **Activar audio** (los navegadores exigen un toque antes de reproducir) y **toca o arrastra por el mapa** para caminar. Usa audífonos.

## Probar con GPS en el teléfono

La geolocalización exige un **contexto seguro**: HTTPS o `localhost`. Abrir la página por la IP de tu red local (`http://192.168...`) suele bloquear el GPS. Opciones:

- Publicar la carpeta `web/` con GitHub Pages (sirve por HTTPS).
- Usar un túnel HTTPS temporal hacia tu servidor local.

Pulsa **Usar GPS**. La página muestra la precisión que reporta el dispositivo.

## Crear tu propia ruta

Copia `datos/ruta_ejemplo.json`, cambia las coordenadas `[longitud, latitud]` y los atributos, y vuelve a generar el GeoJSON. El motor **rechaza** datos faltantes, fuera de rango o con ids repetidos, en lugar de asumir valores en silencio.

Recomendaciones de diseño:

- Radios de 30 a 50 m: el GPS de un teléfono suele errar entre 5 y 20 m, y más entre edificios.
- Separa las zonas lo suficiente para que haya momentos de transición.
- Las coordenadas del ejemplo son de prueba (centro de la Ciudad de México). Reemplázalas por las de tu recorrido.

## Estructura

```text
paisaje-sonoro/
├── motor/escena.py          # validación y traducción a parámetros de audio
├── datos/ruta_ejemplo.json  # ruta de ejemplo (5 zonas)
├── web/index.html           # cliente: mapa, GPS y síntesis de audio
├── web/ruta.geojson         # salida generada
└── tests/test_escena.py     # pruebas del motor
```

Pruebas (requiere `pytest`):

```bash
pip install pytest
pytest -q
```

## Límites conocidos

- No se ha probado en dispositivos reales. Falta verificar la reproducción en iOS y el consumo de batería con GPS continuo.
- Distancias con aproximación plana: válida en recorridos de pocos cientos de metros.
- El audio se detiene si el navegador queda en segundo plano o la pantalla se bloquea.
- Sin brújula ni orientación de la cabeza; el sonido es estéreo simple, no espacial.
- Los atributos (`memoria`, `actividad`, `apertura`) son valores que decide quien diseña la ruta. Si provienen de datos de una comunidad, hace falta un proceso de consentimiento y revisión.

## Hoja de ruta

1. Probar la ruta de ejemplo con GPS en un teléfono y ajustar radios y niveles.
2. Sustituir la síntesis por grabaciones de campo propias o con licencia abierta, con consentimiento de quienes aparezcan.
3. Añadir orientación (brújula) y sonido binaural.
4. Probar una capa de video o realidad aumentada.
5. Versión colectiva: varias personas componiendo en tiempo real.

## Plataforma recomendada

Para el MVP, usa una **PWA en HTML, JavaScript y Web Audio** con el motor
existente en Python:

- Funciona en Android, iOS y escritorio sin una app nativa duplicada.
- GPS, audio web, vídeo, cámara y notificaciones están disponibles desde
  navegadores modernos.
- GitHub Pages sirve la aplicación por HTTPS, requisito de la geolocalización.
- Python genera y valida las rutas; no necesita un servidor mientras el catálogo
  sea estático.
- La carpeta `web/` es una interfaz offline-first que puede instalarse como app.

Cuando se requieran cuentas, rutas privadas, grabaciones o colaboración en
tiempo real, se puede añadir una API abierta con FastAPI y PostgreSQL +
PostGIS. React Native o Flutter deberían esperar hasta que existan funciones
que el navegador no pueda cubrir bien, como reproducción en segundo plano
profunda o integración avanzada con sensores.

### Arquitectura objetivo

```text
datos/*.json ── motor Python ──> API/GeoJSON
                                     │
                                     ├── PWA Web Audio
                                     ├── Vídeo y audio espacial
                                     └── Caché offline

Fase colectiva:
PWA ── HTTPS ── FastAPI ── PostgreSQL/PostGIS
                  └──────── Redis/servicios WebSocket
```

## Licencia

Hereda la licencia del repositorio principal (Apache-2.0).
