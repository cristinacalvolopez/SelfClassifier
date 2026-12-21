# Diccionarios

Los diccionarios de SelfClassifier (atributos, referencias y sentido), con sus correcciones
y adiciones, **no se incluyen en este repositorio**. Son obra de Cristina Calvo López, que
los desarrolló y validó en su tesis doctoral (Calvo López, 2024,
<https://doi.org/10.14201/gredos.158811>). Se reservan todos los derechos sobre ellos.

La aplicación los espera en esta carpeta:

| Archivo | Contenido |
|---|---|
| `atributos.json`, `referencias.json`, `sentido.json` | diccionarios convertidos con `herramientas/build_dictionaries.py` |
| `correcciones_<dimensión>*.csv` | entradas que se mueven o eliminan (columnas según `clasificador/classifier.py`) |
| `adiciones_<dimensión>*.csv` | entradas nuevas |

Sin estos archivos el motor (`clasificador/wordstat.py`) y las pruebas de sintaxis
funcionan, pero la clasificación no.
