# SelfClassifier

Aplicación web para contestar al *Twenty Statements Test* (TST, «¿Quién soy yo?») y
clasificar cada respuesta, con diccionarios, en las tres dimensiones del sistema de
Escobar: **sentido**, **referencias** y **atributos**.

No guarda nada: las respuestas se clasifican en memoria y solo se muestran en pantalla.

> **Los diccionarios no están en este repositorio.** El código (motor, reglas e interfaz)
> es público. Los diccionarios son privados (ver [data/README.md](data/README.md)). Sin
> ellos la aplicación arranca, pero no clasifica.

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

La cascada está documentada en [tst/sentido.py](tst/sentido.py).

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
├── app.py                   servidor web (Flask)
├── tst/
│   ├── wordstat.py          motor de búsqueda con la sintaxis de WordStat
│   ├── classifier.py        reglas de las tres dimensiones y resumen
│   ├── sentido.py           cascada de sentido
│   └── ayudas.py            textos de ayuda
├── templates/, static/      interfaz
├── web_src/                 versión estática: motor en JavaScript y páginas
├── crear_web.py             genera la versión estática (../web/)
├── build_dictionaries.py    convierte los Excel de WordStat en data/*.json
├── exportar_diccionarios.py exporta los diccionarios completos a Excel
├── generar_nombres_ine.py   añade los nombres de pila del INE a las referencias
├── crear_app.sh, macos/     genera la aplicación de macOS
├── crear_paquete.sh, paquete/  paquete para compartir (Windows / Mac)
├── data/                    diccionarios (no incluidos)
└── tests/                   pruebas
```

## Arrancar

Necesitas Python 3.9 o superior y los diccionarios en `data/`.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py --abrir      # http://127.0.0.1:5050
```

Otras formas de distribuirla:

- `./crear_app.sh` genera una aplicación de macOS.
- `./crear_paquete.sh` genera una carpeta y un .zip con lanzador para Windows y Mac.
- `.venv/bin/python crear_web.py` genera un sitio estático que clasifica en el navegador.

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
clasificación se saltan si `data/` está vacía.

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
