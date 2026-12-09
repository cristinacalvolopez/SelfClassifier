# SelfClassifier

**Responde al *Twenty Statements Test* («¿Quién soy yo?») y descubre al momento cómo te
defines.**

SelfClassifier es una aplicación web que clasifica automáticamente las respuestas al
*Twenty Statements Test* (TST) con el sistema tridimensional de Escobar: **sentido**,
**referencias** y **atributos**. Usa los diccionarios desarrollados y validados en
Calvo López (2024) y, para cada frase, explica qué entrada o regla decidió la clasificación.

> **Repositorio privado: contiene los diccionarios** (`data/`). Antes de hacerlo público
> hay que quitarlos y borrarlos del historial: ver [data/README.md](data/README.md).

---

## Índice

1. [Instalación](#instalación)
2. [Cómo se usa](#cómo-se-usa)
3. [Cómo leer los resultados](#cómo-leer-los-resultados)
4. [Usarla desde código (API)](#usarla-desde-código-api)
5. [Compartir la aplicación](#compartir-la-aplicación)
6. [Mantener los diccionarios](#mantener-los-diccionarios)
7. [Cómo clasifica](#cómo-clasifica)
8. [Estructura del proyecto](#estructura-del-proyecto)
9. [Pruebas](#pruebas)
10. [Privacidad](#privacidad)
11. [Autoría y cita](#autoría-y-cita)

---

## Instalación

Necesitas **Python 3.9 o superior** ([python.org](https://www.python.org/downloads/)).
Abre una terminal en la carpeta del proyecto y ejecuta:

**macOS / Linux**

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py --abrir
```

**Windows**

```bat
py -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python app.py --abrir
```

Los dos primeros comandos solo hacen falta la primera vez. El tercero arranca la
aplicación y abre el navegador en <http://127.0.0.1:5050>. Para pararla, pulsa `Ctrl+C`
en la terminal.

En Mac también puedes hacer doble clic en `distribucion/mac/iniciar.command`: prepara el
entorno la primera vez y abre la aplicación.

## Cómo se usa

1. **Portada.** Explica qué es el test. Pulsa **«Comenzar el cuestionario»**.
2. **Cuestionario.** Hay veinte líneas para responder a «¿quién soy yo?», en dos columnas
   (1-10 y 11-20). Escribe lo primero que se te ocurra, en el orden en que se te ocurra.
   - `Enter` pasa a la línea siguiente, no envía el cuestionario.
   - No hace falta rellenar las veinte.
   - Pulsa **«He acabado»** cuando quieras terminar.
3. **Resultados.** Aparecen al momento. Desde ahí puedes **responder de nuevo** o abrir
   las páginas de consulta.
4. **Páginas de consulta.** Están en la barra de arriba de todas las pantallas:
   - **El test y el sistema:** qué es el TST y en qué consiste la codificación de Escobar.
   - **Las categorías:** glosario de todos los códigos.
   - **Autoría y contacto.**

Junto a cada categoría e indicador hay un **icono de ayuda (?)** que explica qué significa.
El pie de página muestra la fecha de la versión: la del último commit o, en las copias sin
repositorio (el .zip y la app de macOS), la de cuando se generaron.

## Cómo leer los resultados

La página de resultados empieza con un resumen en texto (cuántas frases, cuántas son
consensuales y subconsensuales, cuántas tienen referencias y atributos) junto a la figura
del sistema tridimensional. Después vienen cinco tablas numeradas.

| Tabla | Qué muestra |
|---|---|
| **1. Sentido** | cuántas frases hay en cada grupo y categoría (n y %) |
| **2. Referencias** | a qué se refieren las frases (familia y subcategoría) |
| **3. Atributos** | qué atributos aparecen y cuántas veces |
| **4. Indicadores** | diferenciación, complejidad, objetividad, anclaje (primario y secundario) y atribución |
| **5. Frase a frase** | la clasificación de cada respuesta y el **motivo** |

Los colores marcan las tres dimensiones, como en el logo: ámbar el sentido, verde las
referencias y azul los atributos.

**Categorías de sentido**

| Grupo | Categorías |
|---|---|
| Consensuales | física, activa, colectiva, general, relato, propiedad |
| Subconsensuales actitudinales | autoevaluación, autoestima, preferencia, aspiración |
| Subconsensuales globales | creencia, metáfora, duda, indefinición, enunciado sobre otros, evasión |

**Ejemplo**

| Frase | Sentido | Referencias | Atributos |
|---|---|---|---|
| Soy profesora | Activa | Activas › Denominación específica del trabajo | — |
| Me gusta leer | Preferencia | Activas › Actividad complementaria | — |
| Soy muy curiosa | Autoevaluación | — | CURIOSE (con «muy») |
| Tengo dos hermanos | Colectiva | Familiares › Familia nuclear | — |
| Un volcán dormido | Metáfora | — | — |

En cada frase, el **motivo** indica por qué se clasificó así. Por ejemplo, para
«Soy profesora»: *referencias: Activas · consensual: sin categoría subconsensual, se toma
de las referencias*.

## Usarla desde código (API)

Con la aplicación en marcha puedes clasificar respuestas sin pasar por la interfaz:

```bash
curl -X POST http://127.0.0.1:5050/api/clasificar \
     -H "Content-Type: application/json" \
     -d '{"respuestas": ["Soy profesora", "Me gusta leer"]}'
```

Devuelve un JSON con dos claves:

- `frases`: una por respuesta, con `sentido` (código, categoría, grupo y motivo),
  `referencias` y `atributos`.
- `resumen`: las cifras, el sentido, las referencias, los atributos y los indicadores.

Se clasifican como máximo 20 respuestas por petición.

Desde Python, sin servidor:

```python
from clasificador.classifier import Classifier

resultado = Classifier().classify(["Soy profesora", "Me gusta leer"])
print(resultado["frases"][0]["sentido"]["categoria"])   # Activa
```

## Compartir la aplicación

Todo se ejecuta desde la raíz del proyecto. Los resultados se escriben **fuera del
repositorio**, en la carpeta superior.

| Para… | Ejecuta | Genera |
|---|---|---|
| Una app de macOS (doble clic) | `distribucion/mac/crear_app.sh` | `../TST Clasificador.app` |
| Un .zip para Windows y Mac | `distribucion/paquete/crear_paquete.sh` | `../compartir/` |
| Una web estática, sin servidor | `.venv/bin/python distribucion/web/crear_web.py` | `../web/` |

> **Atención:** las tres opciones **llevan dentro los diccionarios**, y cualquiera que las
> reciba puede leerlos. Para ofrecer la app en público sin exponerlos, sirve `app.py`
> desde un servidor. Así los diccionarios se quedan en el servidor y el navegador solo
> recibe los resultados.

## Mantener los diccionarios

Los diccionarios originales son los Excel de WordStat. La app los usa convertidos a JSON
(`data/*.json`) y les aplica después las correcciones y adiciones de `data/*.csv`.

| Tarea | Comando |
|---|---|
| Convertir los Excel en `data/*.json` | `.venv/bin/python herramientas/build_dictionaries.py` |
| Exportar los diccionarios completos a Excel | `.venv/bin/python herramientas/exportar_diccionarios.py` |
| Añadir los nombres de pila del INE | `.venv/bin/python herramientas/generar_nombres_ine.py` |
| Comprobar que la web clasifica igual que Python | `.venv/bin/python evaluacion/comparar_js_python.py jxa` |

Cada CSV de `data/` indica el motivo de cada cambio. Después de modificar los
diccionarios, reinicia la app y vuelve a generar lo que compartas.

## Cómo clasifica

1. **Atributos y referencias** se buscan con sus diccionarios. Las listas de exclusión
   actúan sobre la frase completa.
2. **Consensuales** (física, activa, colectiva, general): solo si la frase no tiene ninguna
   categoría subconsensual. Salen de las familias de referencias.
3. **Cascada de dominancia:** el diccionario de sentido anula el atributo. Después dominan,
   en orden, evasión, aspiración, creencia, preferencia, «sobre otros», relato y propiedad.
4. Si no queda ninguna categoría, la frase es **evasión**.

La cascada está documentada en [clasificador/sentido.py](clasificador/sentido.py).
Las comas, los puntos y signos similares separan cláusulas, que es el ámbito de las reglas.

**Sintaxis de WordStat que reproduce el motor**

| En el diccionario | Significado |
|---|---|
| `ME_GUSTA` | palabras consecutivas |
| `EMPRESARI*`, `CLIENT?` | comodines (varios caracteres / uno) |
| `M[ÚU]SICO` | uno de los caracteres |
| `~^BRILLANTE$` | expresión regular sobre la respuesta completa |
| `@X [A NOT #CAT /A /C]` | regla: A, salvo que haya algo de la categoría CAT en la misma cláusula |
| `NOT AFTER … /C5` | A, salvo que vaya precedido de B a menos de 5 palabras |
| `AND` | A y B en la misma cláusula |

Gana la coincidencia más larga. Si un término está en dos categorías, cuenta en las dos.

## Estructura del proyecto

```
├── app.py                  servidor web (Flask): el punto de entrada
├── requirements.txt
│
├── clasificador/           el motor
│   ├── wordstat.py         búsqueda con la sintaxis de WordStat
│   ├── classifier.py       reglas de las tres dimensiones y resumen
│   ├── sentido.py          cascada de sentido
│   └── ayudas.py           textos de ayuda
├── templates/, static/     la interfaz (páginas, estilos, imágenes)
├── data/                   los diccionarios (JSON + correcciones y adiciones en CSV)
├── tests/                  pruebas
│
├── herramientas/           mantener los diccionarios
├── evaluacion/             validación y auditoría frente al corpus
│
└── distribucion/           formas de repartir la app
    ├── mac/                app de macOS y lanzador de Terminal
    ├── paquete/            carpeta + .zip para Windows y Mac
    └── web/                versión estática en JavaScript
```

## Pruebas

```bash
.venv/bin/python -m pytest tests
```

Las pruebas del motor (sintaxis de WordStat) funcionan sin diccionarios. Las de
clasificación se saltan si `data/` no tiene los diccionarios.

## Privacidad

La aplicación **no guarda nada**. No usa base de datos, cuentas, cookies ni seguimiento.
Las respuestas se clasifican en memoria y desaparecen al cerrar la página. Es una
herramienta para explorar la propia autodefinición, no un diagnóstico ni una prueba
psicológica.

## Autoría y cita

Autora: **Cristina Calvo López**.

La teoría y el desarrollo y la validación de los diccionarios están en su tesis doctoral.
Si usas SelfClassifier, cítala:

> Calvo López, C. (2024). *Autodefinición y modernización: la identidad entre el
> individualismo y la globalización* [Tesis doctoral, Universidad de Salamanca].
> <https://doi.org/10.14201/gredos.158811>

- Distinción consensual / subconsensual: Kuhn y McPartland (1954).
- Sistema tridimensional de sentido, referencia y atribución: Escobar (1983, 1988;
  Escobar et al., 2015, 2018).
- Diccionarios, procedimiento de codificación semiautomática y esta aplicación:
  Calvo López (2024).

Las referencias completas están en la página «El test y el sistema» de la aplicación.
