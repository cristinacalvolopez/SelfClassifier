# SelfClassifier

Aplicación web para contestar al *Twenty Statements Test* (TST, «¿Quién soy yo?») y
clasificar cada respuesta, con diccionarios, en las tres dimensiones del sistema de
Escobar: **sentido**, **referencias** y **atributos**.

No guarda nada: las respuestas se clasifican en memoria y solo se muestran en pantalla.

> **Repositorio privado: contiene los diccionarios** (`data/`). Antes de hacerlo público
> hay que quitarlos y borrarlos del historial: ver [data/README.md](data/README.md).

## Qué hace

- **Cuestionario** de 20 líneas y **resultados** al momento.
- **Resumen por persona:** número de frases, % con atributo y con referencia, distribución
  del sentido por grupo y categoría, referencias por familia y atributos encontrados,
  además de los indicadores de diferenciación, complejidad, objetividad, anclaje y atribución.
- **Análisis de cada frase:** el sentido con el **motivo** de la clasificación (qué entrada
  o regla se aplicó), las referencias con el texto que las activó y los atributos con sus
  modificadores (`no`, `muy`, `poco`…).
- Páginas de documentación: el test y el sistema, glosario de categorías, autoría y contacto.

## Cómo clasifica

1. **Atributos y referencias** se buscan con sus diccionarios. Las listas de exclusión
   actúan sobre la frase completa.
2. **Consensuales** (física, activa, colectiva, general): solo si la frase no tiene ninguna
   categoría subconsensual. Salen de las familias de referencias.
3. **Cascada de dominancia:** el diccionario de sentido anula el atributo. Después dominan,
   en orden, evasión, aspiración, creencia, preferencia, «sobre otros», relato y propiedad.
4. Si no queda ninguna categoría, la frase es **evasión**.

La cascada está documentada en [clasificador/sentido.py](clasificador/sentido.py).

### Sintaxis de WordStat que reproduce el motor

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

## Estructura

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
│   ├── build_dictionaries.py     Excel de WordStat -> data/*.json
│   ├── exportar_diccionarios.py  data/ -> Excel completos
│   └── generar_nombres_ine.py    nombres de pila del INE -> referencias
├── evaluacion/             validación y auditoría frente al corpus
│
└── distribucion/           formas de repartir la app
    ├── mac/                app de macOS (crear_app.sh) y lanzador de Terminal
    ├── paquete/            carpeta + .zip para Windows y Mac (crear_paquete.sh)
    └── web/                versión estática en JavaScript (crear_web.py)
```

Todo se ejecuta desde la raíz del proyecto. Lo que generan los scripts de `distribucion/`
se escribe fuera del repositorio, en la carpeta superior (`../web/`, `../compartir/`,
`../TST Clasificador.app`).

## Arrancar

Necesitas Python 3.9 o superior.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py --abrir      # http://127.0.0.1:5050
```

Otras formas de distribuirla:

- `distribucion/mac/crear_app.sh` genera una aplicación de macOS.
- `distribucion/mac/iniciar.command`: doble clic para arrancarla desde Terminal.
- `distribucion/paquete/crear_paquete.sh` genera una carpeta y un .zip con lanzador para
  Windows y Mac.
- `.venv/bin/python distribucion/web/crear_web.py` genera un sitio estático que clasifica
  en el navegador.

Para cambiar los diccionarios: edita los Excel y ejecuta
`.venv/bin/python herramientas/build_dictionaries.py`.

> **Atención:** la versión estática y los paquetes **llevan dentro los diccionarios**.
> Quien los reciba o visite la web puede leerlos. No los publiques (por ejemplo, en
> GitHub Pages) si los diccionarios deben seguir siendo privados. Para ofrecer la app en
> público sin exponerlos, sirve `app.py` desde un servidor: los diccionarios se quedan en
> el servidor y el navegador solo recibe los resultados.

## Pruebas

```bash
.venv/bin/python -m pytest tests
```

Las pruebas del motor (sintaxis de WordStat) funcionan sin diccionarios. Las de
clasificación se saltan si `data/` no tiene los diccionarios.

## Autoría y referencias

Autora: **Cristina Calvo López**.

La teoría y el desarrollo y la validación de los diccionarios están en su tesis doctoral:

> Calvo López, C. (2024). *Autodefinición y modernización: la identidad entre el
> individualismo y la globalización* [Tesis doctoral, Universidad de Salamanca].
> <https://doi.org/10.14201/gredos.158811>

- Distinción consensual / subconsensual: Kuhn y McPartland (1954).
- Sistema tridimensional de sentido, referencia y atribución: Escobar (1983, 1988;
  Escobar et al., 2015, 2018).
- Diccionarios, procedimiento de codificación semiautomática y esta aplicación:
  Calvo López (2024).

Las referencias completas están en la página «El test y el sistema» de la aplicación.
