"""Añade al diccionario de referencias los nombres de pila del INE (Biosocial › Nombre).

El diccionario original solo trae los nombres que aparecían en el corpus (2.331), así
que «Soy Sergio» se quedaba sin código. Este script toma los nombres del padrón:

    ../Dictionaries/fuentes/INE_nombres_por_edad_media_2025.xlsx
    (INE, «Nombres con frecuencia igual o mayor a 20», datos a 01-01-2025)
    https://www.ine.es/daco/daco42/nombyapel/nombres_por_edad_media.xlsx

y escribe data/adiciones_referencias_nombres.csv. Decisiones:

- Se usan las palabras sueltas de cada nombre («MARIA CARMEN» -> MARIA, CARMEN) con una
  frecuencia total de al menos MIN_FRECUENCIA personas.
- El INE los da sin tildes; cada vocal admite su forma con tilde (J[OÓ]S[EÉ]).
- Se agrupan en una entrada por letra inicial, con la misma regla que los nombres
  originales: `NOT #NOM` anula el nombre si en la cláusula hay un artículo, «de», «mi»,
  «con»… («soy un ángel», «soy de San Juan», «mi hija Lucía»).
- Se excluyen los nombres que son palabras corrientes y que, sin artículo, se usan para
  describirse («soy luz», «soy amor», «leo mucho»): lista PALABRAS, revisada a mano.
- Se excluyen los que ya son una entrada de una sola palabra en otra categoría de algún
  diccionario (un adjetivo, un gentilicio…).

Uso:  .venv/bin/python herramientas/generar_nombres_ine.py   (después, regenera la web o la app)
"""
import csv
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
FUENTE = BASE.parent / "Dictionaries" / "fuentes" / "INE_nombres_por_edad_media_2025.xlsx"
SALIDA = BASE / "data" / "adiciones_referencias_nombres.csv"
RUTA = "REFERENCIA|BIOSOCIAL|NOMBRE"
MIN_FRECUENCIA = 50

# Nombres que también son palabras corrientes (sustantivos, verbos, adjetivos sin entrada
# de atributo, lugares, partículas). Revisados sobre los 1.081 nombres con al menos 100
# personas que aparecen en un diccionario del castellano.
PALABRAS = set("""
EL LA LAS LOS DE DEL Y E I SAN SANTA SANTO SANTOS ES SI AL LE HE DI YE HAN TON ALLA ELLA
NADA SANA SEÑOR NIÑO PAPA MAMA NANA PAPE AMAR AMOR AMADO AMADA AMABLE AMI MIA MIRA TOMA
LEO BAILO SABER VALER NACER MATAR MATA MATE RAMA RAZA RANA RUTA SALES AREA SODA FAN TALLA
IDA ALA TANTA TINA FINA CANTO FAMA
LUZ PAZ MAR SOL LUNA CIELO ESTRELLA ALBA AURORA ALBORADA ALMA ALMAS VIDA ESPIRITU
ROSA FLOR FLORES VIOLETA AZUCENA MARGARITA PALOMA PERLA CRISTAL ESMERALDA CORAL RUBI
JADE AMBAR LLUVIA NIEVE NIEVES BRISA MALVA AMAPOLA GARDENIA MAGNOLIA ORQUIDEA BEGONIA
ACACIA CAMELIA DALIA JAZMIN HORTENSIA IRIS LIRIOS AZAHAR YEDRA ALONDRA CISNE AGUILA
LEON LEONA DELFIN HADA NINFA ESCARLATA AZUL MORENA CELESTE DULCE
ESPERANZA ALEGRIA LIBERTAD FELICIDAD FE GLORIA VICTORIA GRACIA CARIDAD PIEDAD CONSUELO
SOLEDAD DOLORES ANGUSTIA ANGUSTIAS MILAGRO MILAGROS REMEDIO REMEDIOS SALUD HUMILDAD
INOCENTE INOCENCIA PUREZA PURA DIGNA JUSTO JUSTA MODESTO MODESTA GENEROSO GENEROSA
PERFECTO PERFECTA SERENA SEVERO SEVERA CONSTANTE CLARO CLARA BLANCA HERMOSO BELLA LINDA
PRECIOSA DESEADA DIVINA ILUMINADA ILUMINADO BIENVENIDO BIENVENIDA MARAVILLA MARAVILLAS
MITICA ARMONIA MELODIA PASION PLACER PLACERES DELICIA MISERICORDIA PROVIDENCIA CLEMENCIA
CONSTANCIA PRUDENCIA VIRTUDES REFUGIO REPOSO SUCESO MARTIRIO MARTIRES ESCLAVITUD PELIGROS
ANGEL ANGELES ARCANGEL DIOS CRISTO CRISTIANO CRISTIANA VIRGEN MESIAS REY REINA
EMPERATRIZ CORAZON NAZARENO ABAD PASTOR PASTORA CORPUS
CAMINO SENDA FUENTE RIO SELVA MONTE MONTAÑA MONTAÑAS SIERRA VALLE CAMPO PINO OLMO ENCINA
ESPINO BREZO PALMA OLIVA ISLA PUERTO PRADO PRADOS ROMERO MORA CASTILLO VILLA CAPILLA
CORONA CABEZA PIEDRAS AGUAS CRUZ CRUCES DUNA
FRANCES INDIA ARGENTINA GRANADA PERU ROMA ASIA AFRICA AMERICA ARABIA SIRIA LIBIA HOLANDA
IRLANDA ARMENIA PARIS MILAN SIENA
NORMA NOMBRE JUNIOR PRIMO SEGUNDO SEGUNDA MAXIMO MAXIMA REGLA ABRIL DOMINGO VENTURA
TRANSITO CONCHA RAMOS NIRVANA GENESIS ISLAM APOLO VENUS AGORA CASTOR
""".split())

VOCALES = {"A": "[AÁ]", "E": "[EÉ]", "I": "[IÍ]", "O": "[OÓ]", "U": "[UÚÜ]"}


def sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def palabras_ya_en_diccionarios():
    """Entradas de una sola palabra (sin comodines) de los tres diccionarios.

    No cuentan las de Biosocial › Nombre: los nombres originales van sin tilde
    («MARIA», «LUCIA») y el diccionario de referencias distingue tildes, así que
    «María» no coincidía. Se vuelven a incluir aquí, con las dos formas.
    """
    vistas = set()
    for dim in ("atributos", "referencias", "sentido"):
        for e in json.loads((BASE / "data" / f"{dim}.json").read_text(encoding="utf-8"))["entries"]:
            item = e["item"].strip().upper()
            if e["path"][-1] != "NOMBRE" and re.fullmatch(r"[A-ZÁÉÍÓÚÜÑ]+", item):
                vistas.add(sin_tildes(item))
    return vistas


def frecuencias():
    freq = Counter()
    for hoja in pd.read_excel(FUENTE, sheet_name=None, header=None, skiprows=7).values():
        for nombre, n in zip(hoja[1], hoja[2]):
            if isinstance(nombre, str):
                for palabra in nombre.split():
                    freq[palabra.strip().upper()] += int(n)
    return freq


def patron(nombre):
    return "".join(VOCALES.get(c, c) for c in nombre)


def main():
    ya = palabras_ya_en_diccionarios()
    freq = frecuencias()
    nombres = sorted(
        n for n, f in freq.items()
        if f >= MIN_FRECUENCIA and len(n) >= 3 and re.fullmatch(r"[A-ZÑÇ]+", n)
        and n not in PALABRAS and n not in ya
    )
    por_letra = {}
    for n in nombres:
        por_letra.setdefault(n[0], []).append(n)
    with SALIDA.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["item", "ruta", "grupo", "categoria", "motivo"])
        for letra, grupo in sorted(por_letra.items()):
            # los más largos primero, para que la alternativa no corte un nombre
            alternativas = "|".join(patron(n) for n in sorted(grupo, key=len, reverse=True))
            item = f"@NOMBRES_INE_{letra} [~(?<![^_])(?:{alternativas})(?![^_]) NOT #NOM /A /C]"
            w.writerow([item, RUTA, "", "",
                        f"{len(grupo)} nombres de pila del INE (padrón 2025) que empiezan por {letra}"])
    print(f"{len(nombres)} nombres en {len(por_letra)} entradas -> {SALIDA.relative_to(BASE)}")


if __name__ == "__main__":
    main()
