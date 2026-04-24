# Hangman: CLI Arcade Game & Data Analytics

Proyecto Python que combina un juego del ahorcado de terminal con estética
arcade y un notebook de análisis estadístico sobre las partidas registradas.
El juego emite datos a CSV durante la sesión y el notebook los estudia,
formando un ciclo cerrado gameplay → persistencia → análisis.

---

## Módulos del Repositorio

### Hangman CLI & Post-Game Analytics

Juego del ahorcado en Python con interfaz de terminal estilo arcade retro,
persistencia completa en CSV y notebook de análisis estadístico sobre las
partidas registradas. Cubre tanto la capa de aplicación como la de análisis
de datos en un único producto cohesionado.

* **Destacado:** [estadisticas.ipynb](estadisticas.ipynb) — análisis
  estadístico cerrado sobre los datos que el propio juego emite en CSV. Con
  pandas y seaborn se estudia la distribución de palabras por longitud y
  dificultad, el número de usuarios únicos, el top 5 de rondas ganadas, la
  puntuación total y media por jugador, y la distribución global de
  resultados. Convierte el juego en una mini aplicación full-loop (gameplay
  → persistencia → análisis) en lugar de un ejercicio aislado.
* **Hangman Engine:** [hangman.py](hangman.py) — motor encapsulado en una
  única clase con gestión de estado, sistema de rangos estilo arcade (XP,
  niveles y prestigio) y render de ASCII art reactivo al número de intentos
  fallidos.
* **Persistencia Multi-CSV:** tres ficheros desacoplados por responsabilidad,
  [words.csv](words.csv) (diccionario con dificultad),
  [games.csv](games.csv) (sesiones completas) y
  [rounds_in_games.csv](rounds_in_games.csv) (rondas individuales con
  resultado), facilitando su consumo posterior en el análisis.
* **Sistema de Ranking:** Salón de la Fama con podio, resaltado del usuario
  actual y agregación de puntuaciones a partir del histórico completo
  ([main.py](main.py)).
* **Menú Interactivo sin Dependencias:** flujo de navegación con bucle
  post-partida (reintentar / menú / salir) y validación de entradas usando
  solo librería estándar.
* **Identidad Visual Coherente:** paleta magenta arcade en los gráficos del
  notebook alineada con la estética del juego, titulares con iconos
  consistentes y separación clara entre secciones analíticas.

---

## Stack Tecnológico

* **Lenguaje:** Python 3.11+
* **Análisis de Datos:** pandas, seaborn, matplotlib
* **Notebook:** Jupyter (ipykernel, nbconvert)
* **Herramientas:** venv, Git
* **Metodologías:** OOP, Clean Code, separación de responsabilidades,
  documentación con docstrings.

---

## Puesta en Marcha

Requiere **Python 3.11+**.

```bash
python -m venv venv
source venv/Scripts/activate        # Windows (Git Bash)
# venv\Scripts\activate              # Windows (PowerShell / CMD)
# source venv/bin/activate           # macOS / Linux
pip install -r requirements.txt
```

### Jugar

```bash
python main.py
```

### Abrir el análisis estadístico

```bash
jupyter notebook estadisticas.ipynb
```

---

## Arquitectura del Módulo

```
hangman-python/
├── main.py                    Punto de entrada y menú principal
├── hangman.py                 Motor del juego (clase Hangman, colores, utilidades)
├── estadisticas.ipynb         Notebook de análisis estadístico de las partidas
├── words.csv                  Diccionario del juego (palabra + dificultad)
├── games.csv                  Registro histórico de partidas completas
├── rounds_in_games.csv        Registro de rondas individuales
├── requirements.txt           Dependencias Python del proyecto
└── README.md
```

---

**Desarrollado por:** Susana Bitar
