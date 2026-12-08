# roblox-assets

Biblioteca de recursos (ropa, caras, accesorios y objetos) que usa la skill **roblox-story-shorts** de Gemini para vestir a los personajes y armar los escenarios de tus videos estilo Roblox.

La skill lee `manifest.json`, descarga cada archivo por su ruta desde la CDN de jsDelivr y arma a los personajes con código. **Los cuerpos no hay que subirlos**: la skill construye el avatar de bloques (estilo R6) y le pone encima lo que subas aquí.

![ejemplos](docs/preview-ejemplos.png)

## Qué subir y dónde

| Qué | Carpeta | Formato | Medida | Ejemplo incluido |
|---|---|---|---|---|
| Caras | `faces/` | PNG con fondo transparente | cuadrada, 256×256 (mínimo 128×128) | `happy.png`, `shocked.png`, `angry.png`… |
| Camisas | `clothes/shirts/` | PNG con transparencia | **585×559** (plantilla clásica) | `shirt-flame-black.png` |
| Pantalones | `clothes/pants/` | PNG con transparencia | **585×559** | `pants-jeans-blue.png` |
| Pelo | `accessories/hair/` | GLB | menos de 5 MB | `hair-spiky-gray.glb`, `hair-afro-black.glb` |
| Gorros, sombreros y cascos | `accessories/hats/` | GLB | menos de 5 MB | `hat-cap-red.glb`, `helmet-knight-gray.glb` |
| Gafas | `accessories/glasses/` | GLB | menos de 5 MB | `glasses-round-black.glb` |
| Máscaras | `accessories/masks/` | GLB | menos de 5 MB | `mask-ninja-black.glb`, `mask-luchador-red.glb` |
| Barbas y bigotes | `accessories/face/` | GLB | menos de 5 MB | `beard-white-long.glb` |
| Objetos en la mano | `accessories/held/` | GLB | menos de 5 MB | `blaster-toy.glb`, `sword-steel.glb` |
| Mochilas y capas | `accessories/back/` | GLB | menos de 5 MB | `backpack-red.glb`, `cape-red.glb` |
| Objetos del mundo | `props/` | GLB | menos de 5 MB | `house-blue.glb`, `pine-tree.glb` |
| Personajes guardados | `cast/` | JSON | — | `veteran.json`, `rookie.json` |

Las carpetas que empiezan con `_` (por ejemplo `clothes/_templates/`) son guías: la skill las ignora. En `clothes/_templates/template-labeled.png` tienes la plantilla con cada cara marcada (la flecha de cada cuadro apunta hacia arriba) para pintar tu ropa encima.

## Reglas de los archivos

- **Nombre = id.** Minúsculas, números y guiones, sin espacios ni tildes: `shirt-flame-black.png`. Ese nombre es el id que usa la skill.
- **Ropa:** PNG de 585×559 con la plantilla clásica de Roblox. Camisa = torso y brazos; pantalón = torso y piernas (mismas coordenadas que los brazos). Lo transparente deja ver la piel.
- **Cabeza:** cubo de 1,2 unidades centrado en el origen y mirando a +Z. Todo accesorio de cabeza se modela con su origen en el **centro de la cabeza**. Para otro punto de anclaje usa `attach` en `_info.json` (`head`, `torso`, `hand_r`, `hand_l`).
- **Objetos en la mano:** se modelan como si el brazo colgara hacia abajo y el objeto continuara hacia **-Y** desde la mano.
- **Escala:** 1 unidad = 1 stud; el avatar mide 5,2 unidades de alto.
- **Peso:** jsDelivr no sirve archivos de más de 20 MB (el script los marca como error) y conviene mantener cada GLB bajo 5 MB. Evita Git LFS.
- **Exporta los modelos como `.glb`** (glTF Binary). En Blender: Archivo, Exportar, glTF 2.0, formato "glTF Binary".

## Describe cada recurso

Cada carpeta tiene un `_info.json` con una descripción corta por id. Es lo que lee la skill para elegir bien, así que sé concreto (en español o inglés):

```json
{
  "hair-spiky-gray": { "desc": "gray spiky messy hair (elderly or punk look)" },
  "hat-cap-red": { "desc": "red baseball cap", "offset": [0, 0.02, 0], "scale": 1 }
}
```

Puedes ajustar `offset` (x, y, z), `rotation` (grados) y `scale` de un accesorio si no queda bien puesto.

## Personajes guardados (cast)

Un personaje que repites en varios videos se guarda como `cast/nombre.json`:

```json
{
  "id": "veteran",
  "description": "grumpy veteran: gray spiky hair, round sunglasses, long white beard",
  "skin": "#e9b98f",
  "shirt": "shirt-flame-black",
  "pants": "pants-black-cargo",
  "face": "smug",
  "accessories": ["hair-spiky-gray", "glasses-round-black", "beard-white-long"]
}
```

## Crear accesorios (cascos, pelo, máscaras, barbas, sombreros, gafas)

Abre `tools/accessory-maker.html` en tu navegador (necesita internet para cargar three.js). Es la forma más rápida porque todo sale ya con la escala, el origen y la orientación que espera la skill:

1. Elige una **plantilla** (hay 30: pelo, gorros, cascos, máscaras, barbas, gafas, espada, mochila, capa) o empieza **en blanco**.
2. Edita las piezas: agrega cajas, cilindros, conos, esferas, domos y cuñas; muévelas, gíralas, escálalas y cámbiales el color. Con **Espejo** una pieza se copia al otro lado de la cabeza.
3. Pon un **id** (minúsculas y guiones), la **categoría** y una **descripción** corta.
4. **Descargar .glb**, cópialo a la carpeta que te indica la herramienta y pega en el `_info.json` de esa carpeta la línea que da **Copiar línea para _info.json**.
5. Corre `tools/build_manifest.py` como se explica más abajo.

![accesorios](docs/preview-accesorios.png)

Máscaras incluidas (ninja, pasamontañas, luchador, antifaz de héroe, quirúrgica, de gas, calavera y bandana):

![máscaras](docs/preview-mascaras.png)

Con **Guardar proyecto** puedes volver a editar un accesorio más tarde. Las plantillas del repo se hicieron con esta herramienta, así que puedes abrirlas y modificarlas.

Para accesorios muy detallados (formas orgánicas, texturas) usa **Blockbench** (gratis, exporta GLB) o descarga modelos de **poly.pizza** (filtra por CC0 o CC-BY). Los modelos descargados casi nunca vienen en la escala ni con el origen correctos: ajústalos con `offset`, `rotation` y `scale` en el `_info.json`, o ábrelos en tu editor y centra el origen en la cabeza.

## Flujo de trabajo cada vez que agregues recursos

1. Copia los archivos a su carpeta (con nombre válido) y escribe su descripción en el `_info.json` de esa carpeta.
2. Regenera el manifest y actualiza el catálogo dentro de la skill (necesitas Python 3; Pillow es opcional):

   ```bash
   python tools/build_manifest.py --base https://cdn.jsdelivr.net/gh/TU_USUARIO/roblox-assets@v2/ --skill ruta/a/roblox-story-shorts.md
   ```

   El script valida nombres, medidas y pesos, escribe `manifest.json` y `catalog.txt`, y reemplaza solo el bloque entre `<!-- CATALOG:START -->` y `<!-- CATALOG:END -->` de la skill.
3. Sube los cambios a GitHub y crea un release nuevo (`v2`, `v3`…). Las versiones etiquetadas se sirven estables; una rama como `main` se guarda en caché y puede tardar en actualizarse.
4. Pega la skill actualizada en Gemini.

## Subirlo a GitHub (la primera vez)

**Desde el navegador:**
1. En github.com crea un repositorio nuevo llamado `roblox-assets` y márcalo como **Public** (jsDelivr solo sirve repositorios públicos).
2. Add file, Upload files: arrastra el **contenido** de esta carpeta y confirma con Commit. Por el navegador el límite es de 25 MB por archivo; si subes muchos archivos, hazlo por tandas.
3. Releases, Create a new release: escribe el tag `v1` y publica.
4. Tu base queda así: `https://cdn.jsdelivr.net/gh/TU_USUARIO/roblox-assets@v1/`. Compruébala abriendo en el navegador `.../manifest.json`: debe mostrar el JSON.

**Con comandos:**
```bash
git init && git add . && git commit -m "recursos iniciales"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/roblox-assets.git
git push -u origin main
git tag v1 && git push origin v1
```

## Probar que Gemini puede leer tu repositorio

1. En `tests/canvas-test.html` cambia `TU_USUARIO` por tu usuario de GitHub (aparece una sola vez).
2. Pega ese HTML en Canvas de Gemini, o ábrelo en tu navegador, y revisa las líneas `[OK]`.
3. Si algo dice `[FALLA]`, copia el texto de la página y envíaselo a Claude. Esa prueba también comprueba WebGL y WebCodecs, que necesita la exportación del MP4.

## Licencias (importante)

- Sube solo cosas **tuyas** o con licencia que lo permita (CC0, o CC-BY con atribución anotada en `CREDITS.md`).
- No copies ropa, caras ni accesorios del catálogo de Roblox hechos por otros creadores: tienen dueño.
- Los ejemplos incluidos (generados con `tools/make_examples.py` y `tools/accessory-maker.html`) son originales y están en CC0. Puedes borrarlos cuando tengas los tuyos (elimina el archivo y su línea en `_info.json`).

## Dónde conseguir más

| Qué | Fuente | Licencia |
|---|---|---|
| Plantillas oficiales de camisa y pantalón | create.roblox.com/docs/avatar/classic-clothing | uso para crear ropa |
| Editor gratis para pintar ropa con vista 3D | github.com/cvipdebug/roblox-outfit-studio | MIT |
| Caras y emociones | Kenney "Emotes Pack" (opengameart.org/content/emotes-pack) | CC0 |
| Pelo, gorros, gafas (GLB) | poly.pizza (filtra por CC0 o CC-BY y descarga GLB); opengameart.org | CC0 / CC-BY |
| Casas, árboles, mundo | Kenney "City Kit (Suburban)" (kenney.nl/assets/city-kit-suburban) | CC0 |
| Crear tus propios modelos | `tools/accessory-maker.html` (incluida) o Blockbench (gratis, exporta GLB) | — |
