"""Explicaciones breves que se muestran al pasar por encima de cada código.

Las usa la página de resultados: junto a cada grupo, categoría, familia de referencias e
indicador aparece un signo de interrogación que abre un cuadro con estos textos. Están
resumidos del apartado «Saber más» y del sistema de Calvo López (2024).
"""

GRUPOS = {
    "Consensuales": "Respuestas objetivas: se entienden sin que quien las escribe tenga que "
                    "explicarlas, porque remiten a hechos o a grupos socialmente reconocidos. "
                    "Es la mitad «consensual» de la clasificación de Kuhn y McPartland (1954).",
    "Subconsensuales actitudinales": "Respuestas subjetivas en las que la persona expresa su "
                                     "modo de ser, valorarse, preferir o desear. Harían falta "
                                     "aclaraciones suyas para entenderlas del todo.",
    "Subconsensuales globales": "Respuestas subjetivas que no describen cómo es la persona: "
                                "opiniones generales, imágenes, dudas, frases vagas, enunciados "
                                "sobre otros o respuestas que esquivan la pregunta.",
}

SENTIDO = {
    "FISICA": "Rasgos objetivos de la persona que no admiten graduación: nombre, edad, género, "
              "aspecto físico o salud. Por ejemplo, «tengo 34 años».",
    "ACTIVA": "Lo que la persona hace: su profesión, sus estudios, sus aficiones o sus hábitos, "
              "mencionados sin valorarlos. Por ejemplo, «soy enfermera».",
    "COLECTIVA": "Pertenencia a un grupo reconocible: familia, amistades, asociaciones, "
                 "territorio, religión o ideología. Por ejemplo, «madre de dos hijos».",
    "GENERALES": "Definiciones abstractas que valdrían para cualquier persona, sin distinguirla "
                 "de las demás. Por ejemplo, «un ser humano».",
    "RELATO": "La frase cuenta algo del pasado, en forma de narración, sin afirmar una "
              "identidad. Por ejemplo, «me casé muy joven».",
    "PROPIEDAD": "La persona se define por lo que posee, sin referencias sociales. Por ejemplo, "
                 "«tengo una casa en la playa».",
    "AUTOEVALUACION": "La persona se describe con adjetivos referidos a sí misma: cómo es. Es la "
                      "categoría más frecuente y basta un calificativo para que la frase entre "
                      "aquí. Por ejemplo, «soy paciente».",
    "AUTOESTIMA": "La persona se valora en conjunto, no en un rasgo concreto: cómo se siente "
                  "consigo misma. Por ejemplo, «estoy contenta conmigo misma».",
    "PREFERENCIAS": "Gustos y aficiones expresados como inclinación, con fórmulas del tipo «me "
                    "gusta» u «odio». Por ejemplo, «me encanta el mar».",
    "ASPIRACIONES": "Deseos, metas y proyectos de futuro. Se reconocen por los verbos en futuro "
                    "o en condicional. Por ejemplo, «quiero ser profesora».",
    "CREENCIAS": "Opiniones y valores sobre el mundo, incluidas las ideas políticas y "
                 "religiosas, formuladas de manera general. Por ejemplo, «creo en la igualdad».",
    "METAFORA": "La persona se define con una imagen que no se usa en sentido literal. Por "
                "ejemplo, «soy una esponja».",
    "DUDA": "La persona dice no saber quién es o desconocerse a sí misma. Por ejemplo, «no sé "
            "cómo soy».",
    "INDEFINICION": "Respuestas muy vagas o de tono nihilista, que no permiten deducir nada "
                    "sobre la persona. Por ejemplo, «uno más».",
    "SOBRE OTROS": "La frase habla de otras personas, animales u objetos, no de quien responde. "
                   "Por ejemplo, «mi padre es profesor».",
    "EVASION": "La frase no responde a la pregunta, comenta el propio cuestionario o no aporta "
               "nada interpretable. Por ejemplo, «¿qué hora es?».",
}

REFERENCIAS = {
    "BIOSOCIAL": "Rasgos objetivos de la propia persona: nombre y apellidos, género, edad, "
                 "aspecto físico y salud.",
    "FAMILIARES": "La familia y el hogar: pareja y estado civil, familia nuclear, familia "
                  "extensa y tipo de vivienda.",
    "GRUPAL": "Grupos a los que se pertenece o con los que se convive: grupo primario no "
              "familiar (amistades, vecindario), grupo secundario (asociaciones, clubes) y el "
              "«otro generalizado» («la gente», «los demás»).",
    "ACTIVA": "El mundo de la actividad: profesión concreta, roles laborales, falta de trabajo, "
              "estudios y actividades de ocio.",
    "SOCIAL": "Inserción social más amplia: identidad local, regional, nacional o "
              "supranacional, étnica, religiosa, política, clase social, orientación sexual y "
              "personalidades citadas.",
    "GENÉRICA": "Referencias aplicables a cualquier persona: definiciones universales y "
                "partitivos materiales o sociales («parte de la sociedad»).",
}

INDICADORES = {
    "Diferenciación": "Porcentaje de las veinte líneas que se han utilizado. Mide cuántas "
                      "facetas distintas nombra la persona al definirse: cuanto más alto, más "
                      "rica es la autodefinición.",
    "Complejidad": "Número de palabras escritas, expresado sobre el máximo de la muestra de "
                   "referencia. Mide la elaboración del lenguaje con que la persona se describe.",
    "Objetividad": "Equilibrio entre respuestas consensuales (objetivas) y subconsensuales "
                   "(subjetivas). Es la dimensión original de Kuhn y McPartland (1954): por "
                   "encima de 50 predomina la definición objetiva; por debajo, la subjetiva.",
    "Anclaje": "Referencias a grupos y roles sociales por cada respuesta. Mide cuánto se define "
               "la persona por su posición social, y no por sus cualidades individuales.",
    "Anclaje primario": "Parte del anclaje que corresponde a la familia y al grupo de relación "
                        "cercana: los vínculos más íntimos.",
    "Anclaje secundario": "Parte del anclaje que corresponde a grupos más amplios: asociaciones, "
                          "trabajo, estudios, territorio, ideología o religión.",
    "Atribución": "Porcentaje de respuestas en las que la persona se describe con cualidades "
                  "propias (autoevaluación o autoestima). Según Calvo López (2024), es el rasgo "
                  "que más crece en las sociedades individualizadas.",
}

CIFRAS = {
    "frases": "Número de respuestas escritas, de las veinte posibles. Cada una se clasifica por "
              "separado.",
    "consensuales": "Porcentaje de respuestas objetivas, que se entienden sin explicación.",
    "subconsensuales": "Porcentaje de respuestas subjetivas, que necesitarían una aclaración de "
                       "quien las escribe.",
    "frases con atributo": "Porcentaje de respuestas que contienen algún adjetivo calificativo "
                           "referido a la propia persona.",
    "frases con referencia": "Porcentaje de respuestas que mencionan alguna entidad: personas, "
                             "grupos, lugares, actividades…",
}

ATRIBUTOS = ("Adjetivos calificativos referidos a quien responde, y locuciones que funcionan "
             "como tales. El código reúne las variantes de género y número: TRABAJADORE agrupa "
             "«trabajador» y «trabajadora».")
