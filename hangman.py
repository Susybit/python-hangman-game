import csv
import random
import uuid
import os
import time
from datetime import datetime


# Constantes y rutas base
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

if os.name == "nt":
    os.system("")

class Colors:
    """Colores estilo Arcade / 8-bit"""
    GREEN = '\033[92m'       # 1-UP / Aciertos
    RED = '\033[91m'         # Game Over / Daño
    YELLOW = '\033[93m'      # Monedas / UI principal
    CYAN = '\033[96m'        # Player 1 / Textos
    MAGENTA = '\033[95m'     # Títulos Arcade
    DIM = '\033[2m'          # Sombras
    BOLD = '\033[1m'         # Resaltado
    WHITE = '\033[97m'        # Valores destacados
    RESET = '\033[0m'

# Estados gráficos del ahorcado
HANGMAN_STAGES = [
    f"""
   {Colors.YELLOW}  +---+{Colors.RESET}
   {Colors.YELLOW}  |   |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}========={Colors.RESET}
    """,
    f"""
   {Colors.YELLOW}  +---+{Colors.RESET}
   {Colors.YELLOW}  |   |{Colors.RESET}
   {Colors.CYAN}  O{Colors.YELLOW}   |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}========={Colors.RESET}
    """,
    f"""
   {Colors.YELLOW}  +---+{Colors.RESET}
   {Colors.YELLOW}  |   |{Colors.RESET}
   {Colors.CYAN}  O{Colors.YELLOW}   |{Colors.RESET}
   {Colors.CYAN}  |{Colors.YELLOW}   |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}========={Colors.RESET}
    """,
    f"""
   {Colors.YELLOW}  +---+{Colors.RESET}
   {Colors.YELLOW}  |   |{Colors.RESET}
   {Colors.CYAN}  O{Colors.YELLOW}   |{Colors.RESET}
   {Colors.CYAN} /|{Colors.YELLOW}   |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}========={Colors.RESET}
    """,
    f"""
   {Colors.YELLOW}  +---+{Colors.RESET}
   {Colors.YELLOW}  |   |{Colors.RESET}
   {Colors.CYAN}  O{Colors.YELLOW}   |{Colors.RESET}
   {Colors.CYAN} /|\\{Colors.YELLOW}  |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}========={Colors.RESET}
    """,
    f"""
   {Colors.YELLOW}  +---+{Colors.RESET}
   {Colors.YELLOW}  |   |{Colors.RESET}
   {Colors.CYAN}  O{Colors.YELLOW}   |{Colors.RESET}
   {Colors.CYAN} /|\\{Colors.YELLOW}  |{Colors.RESET}
   {Colors.CYAN} /{Colors.YELLOW}    |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}========={Colors.RESET}
    """,
    f"""
   {Colors.YELLOW}  +---+{Colors.RESET}
   {Colors.YELLOW}  |   |{Colors.RESET}
   {Colors.RED}  O{Colors.YELLOW}   |{Colors.RESET}
   {Colors.RED} /|\\{Colors.YELLOW}  |{Colors.RESET}
   {Colors.RED} / \\{Colors.YELLOW}  |{Colors.RESET}
   {Colors.YELLOW}      |{Colors.RESET}
   {Colors.YELLOW}========={Colors.RESET}
    """
]

MAX_ATTEMPTS = 6

def get_path(filename):
    """
    Devuelve la ruta absoluta de un fichero relativo al directorio del juego.
    
    :param filename: Nombre del archivo.
    :return: Ruta absoluta completa.
    """
    return os.path.join(BASE_DIR, filename)

def clear_screen():
    """Limpia la terminal de comandos de forma cruzada (Windows/Unix)."""
    os.system("cls" if os.name == "nt" else "clear")

def show_loading(text="CARGANDO", duration=1.5):
    """
    Muestra un efecto visual de carga progresiva mediante una barra animada.
    
    :param text: Texto base que se muestra junto a la animación.
    :param duration: Duración total de la animación en segundos.
    """
    steps = 6
    print(f"\n   {Colors.YELLOW}{text}{Colors.RESET} ", end="", flush=True)
    for i in range(steps + 1):
        bar = f"{Colors.WHITE}{Colors.BOLD}█ {Colors.RESET}" * i + f"{Colors.DIM}· {Colors.RESET}" * (steps - i)
        print(f"\r   {Colors.YELLOW}{text}{Colors.RESET}  {bar}", end="", flush=True)
        time.sleep(duration / steps)
    print("\n")

def type_effect(text, color=Colors.RESET, speed=0.04):
    """
    Imprime un texto en pantalla con efecto de máquina de escribir clásica.
    
    :param text: Cadena de texto a mostrar.
    :param color: Código ANSI de color para el texto.
    :param speed: Intervalo en segundos entre cada carácter impreso.
    """
    print(color, end="", flush=True)
    for char in text:
        print(char, end="", flush=True)
        time.sleep(speed)
    print(Colors.RESET)


class Hangman:
    """Clase principal (Motor del juego Arcade)."""

    def __init__(self):
        self.words = {"facil": [], "medio": [], "dificil": []}
        self.used_words = []
        self.username = ""
        self.game_id = str(uuid.uuid4())
        self.rounds_info = []
        self.total_score = 0
        self.start_date = None
        self.end_date = None

    @staticmethod
    def get_prestige_info(username):
        """
        Calcula la experiencia (XP), el nivel y el rango del jugador basándose en su historial.
        
        :param username: Nombre del jugador a consultar.
        :return: Diccionario con la información del prestigio (total_xp, level, xp_progress, xp_needed, rank).
        """
        games_path = get_path("games.csv")
        total_xp = 0
        if os.path.exists(games_path):
            with open(games_path, "r", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row["username"].upper() == username.upper():
                        total_xp += int(row["final_score"])
        
        # Fórmula de nivel: Nivel 1 = 0 XP, Nivel 2 = 3 XP, Nivel 3 = 9 XP (3*L*(L-1)/2)
        # Aproximación inversa: L = (1 + sqrt(1 + 8*XP/3)) / 2
        import math
        level = 1
        if total_xp > 0:
            level = int((1 + math.sqrt(1 + (8 * total_xp / 3))) / 2)
        
        # XP para el siguiente nivel
        next_level_total_xp = int(3 * level * (level + 1) / 2)
        current_level_base_xp = int(3 * (level - 1) * level / 2)
        xp_in_current_level = total_xp - current_level_base_xp
        xp_needed_for_next = next_level_total_xp - current_level_base_xp
        
        return {
            "total_xp": total_xp,
            "level": level,
            "xp_progress": xp_in_current_level,
            "xp_needed": xp_needed_for_next,
            "rank": Hangman.get_tier_name(level)
        }

    @staticmethod
    def get_tier_name(level):
        """
        Devuelve el nombre del rango (tier) correspondiente a un nivel específico.
        
        :param level: Nivel numérico del jugador.
        :return: Cadena de texto con el título del rango.
        """
        if level <= 5: return "ALMA PERDIDA"
        if level <= 15: return "CAZADOR DE SOMBRAS"
        if level <= 35: return "VERDUGO DE HIERRO"
        if level <= 60: return "AMO DEL CADALSO"
        return "DIOS DE LA HORCA"

    def load(self, filename):
        """
        Carga las palabras del fichero CSV y las categoriza por dificultad.
        Garantiza que no ocurran errores si el CSV carece de metadatos adicionales.
        
        :param filename: Nombre del fichero CSV a cargar.
        :return: True si se carga correctamente, False en caso de error o archivo inexistente.
        """
        filepath = get_path(filename)
        try:
            with open(filepath, "r", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    word = row.get("word", "").strip().lower()
                    if not word:
                        continue
                    # Extraemos la dificultad o usamos 'medio' como fallback robusto
                    diff = row.get("difficulty", "medio").strip().lower()
                    if diff in self.words:
                        self.words[diff].append(word)
                    else:
                        self.words["medio"].append(word)
            return True
        except FileNotFoundError:
            print(f"\n   {Colors.RED}ERROR ROM: '{filename}' NO ENCONTRADO.{Colors.RESET}")
            return False

    def get_number_of_words(self):
        """
        Verifica si se han cargado el mínimo de palabras requeridas.
        
        :return: True si el conjunto total de palabras es mayor o igual a 30, False de lo contrario.
        """
        total = len(self.words["facil"]) + len(self.words["medio"]) + len(self.words["dificil"])
        return total >= 30

    def select_word(self, round_number):
        """
        Selecciona de forma aleatoria una palabra.
        La dificultad elegida depende del nivel del jugador y de la ronda actual.
        
        :param round_number: Número de la ronda actual (1, 2 o 3).
        :return: Cadena de texto con la palabra elegida.
        """
        prestige = Hangman.get_prestige_info(self.username)
        level = prestige["level"]
        
        # Lógica de dificultad adaptativa
        # Nivel 1-5: F, M, D
        # Nivel 6-15: M, D, D
        # Nivel 16+: D, D, D (¡Reto máximo!)
        
        if level <= 5:
            mapping = {1: "facil", 2: "medio", 3: "dificil"}
        elif level <= 15:
            mapping = {1: "medio", 2: "dificil", 3: "dificil"}
        else:
            mapping = {1: "dificil", 2: "dificil", 3: "dificil"}
            
        target_diff = mapping.get(round_number, "medio")
        available = [w for w in self.words[target_diff] if w not in self.used_words]
        
        # Fallback si se acaban las de esa dificultad
        if not available:
            all_words = self.words["facil"] + self.words["medio"] + self.words["dificil"]
            available = [w for w in all_words if w not in self.used_words]
            
        word = random.choice(available)
        self.used_words.append(word)
        return word

    def display_word(self, word, guessed_letters):
        """
        Genera la representación visual de la palabra, ocultando las letras no adivinadas.
        
        :param word: La palabra que se está adivinando en la ronda.
        :param guessed_letters: Conjunto (set) de letras que el jugador ya ha acertado.
        :return: Cadena de texto formateada para mostrar en pantalla.
        """
        result = ""
        for letter in word:
            if letter in guessed_letters:
                result += f"{Colors.GREEN}{Colors.BOLD} {letter.upper()} {Colors.RESET}"
            else:
                result += f"{Colors.DIM} ▒ {Colors.RESET}"
        return result.strip()

    def show_lives(self, failures):
        """
        Devuelve la representación visual de las vidas (corazones) restantes.
        
        :param failures: Número actual de fallos cometidos.
        :return: Cadena de texto renderizando los corazones.
        """
        remaining = MAX_ATTEMPTS - failures
        hearts = f"{Colors.RED}♥ {Colors.RESET}" * remaining
        empty = f"{Colors.DIM}♥ {Colors.RESET}" * failures
        return f"{hearts}{empty}"

    def show_alphabet(self, correct_letters, wrong_letters):
        """
        Genera el teclado virtual compacto coloreando las letras según los aciertos y fallos.
        
        :param correct_letters: Conjunto de letras acertadas.
        :param wrong_letters: Conjunto de letras falladas.
        :return: Cadena de texto multilínea con el teclado virtual.
        """
        alphabet = "abcdefghijklmnopqrstuvwxyz"
        padding = " " * 11
        keyboard = padding
        
        for i, char in enumerate(alphabet):
            if char in correct_letters:
                keyboard += f"{Colors.GREEN}[{char.upper()}]{Colors.RESET} "
            elif char in wrong_letters:
                keyboard += f"{Colors.RED}[{char.upper()}]{Colors.RESET} "
            else:
                keyboard += f"{Colors.DIM} {char.upper()} {Colors.RESET} "
                
            if (i + 1) % 9 == 0:
                keyboard += f"\n{padding}"
                
        return keyboard.rstrip()

    def validate_input(self, text):
        """
        Valida que la entrada del usuario cumpla los requisitos (único carácter, letra válida).
        
        :param text: Cadena introducida por el usuario.
        :return: Tupla (Booleano indicando si es válido, Mensaje de error si aplica).
        """
        if len(text) != 1:
            return False, f"{Colors.RED}>> ⚠️  ¡SOLO 1 CARACTER!{Colors.RESET}"
        if not text.isalpha():
            return False, f"{Colors.RED}>> ⚠️  ¡SOLO LETRAS!{Colors.RESET}"
        return True, ""

    def show_header(self, round_number, failures):
        """
        Muestra la interfaz superior (HUD) con la información del jugador y estado de la partida.
        
        :param round_number: Número de la ronda actual.
        :param failures: Cantidad de intentos fallidos.
        """
        prestige = Hangman.get_prestige_info(self.username)
        print(f"{Colors.MAGENTA}{'=' * 60}{Colors.RESET}")
        
        # Anchos fijos reajustados para no superar los 60 caracteres totales
        w1, w2 = 18, 24
        
        # Línea 1: JUGADOR | RANGO | LVL
        jug_text = f"{Colors.CYAN}JUGADOR:{Colors.RESET} {Colors.WHITE}{self.username[:10]}{Colors.RESET}"
        ran_text = f"{Colors.CYAN}RANGO:{Colors.RESET} {Colors.WHITE}{prestige['rank'][:18]}{Colors.RESET}"
        lvl_text = f"{Colors.CYAN}LEVEL:{Colors.RESET} {Colors.WHITE}{prestige['level']}{Colors.RESET}"
        
        # Formateo con padding manual para compensar códigos ANSI
        line1 = f"  {jug_text:<{w1+18}} | {ran_text:<{w2+18}} | {lvl_text}"
        print(line1)
        
        # Línea 2: SCORE | VIDAS
        sco_text = f"{Colors.CYAN}SCORE:{Colors.RESET} {Colors.WHITE}{self.total_score * 1000}{Colors.RESET}"
        vid_text = f"{Colors.CYAN}VIDAS:{Colors.RESET} {self.show_lives(failures)}"
        
        line2 = f"  {sco_text:<{w1+18}} | {vid_text}"
        print(line2)
        
        print(f"{Colors.MAGENTA}{'=' * 60}{Colors.RESET}\n")

    def play_round(self, round_number):
        """
        Ejecuta el bucle de juego para una ronda individual gestionando los intentos, la representación 
        gráfica y la validación de letras.
        
        :param round_number: Número de la ronda a jugar.
        :return: Diccionario con los resultados de la ronda ('word', 'user_trys', 'victory').
        """
        word = self.select_word(round_number)
        correct_letters = set()
        wrong_letters = set()
        failures = 0
        feedback_msg = "" 

        # Formato dinamico de espaciado para el tablero
        padd_word = " " * (26 - len(word))

        while failures < MAX_ATTEMPTS:
            clear_screen()
            self.show_header(round_number, failures)
            
            # Canvas
            centered_hangman = "\n".join(" " * 22 + line for line in HANGMAN_STAGES[failures].splitlines())
            print(centered_hangman)
            
            # Palabra centrada
            print(f"\n{padd_word}{self.display_word(word, correct_letters)}\n")
            
            # HUD de Información de Ronda y Longitud (Según diseño solicitado)
            info_hud = f"🕹️  RONDA: {round_number}/3  |  SIZE  : {len(word)}"
            # Centramos el HUD (60 es el ancho del header)
            padding_hud = " " * ((60 - len(info_hud)) // 2)
            print(f"{padding_hud}{info_hud}\n")
            
            # Abecedario
            print(f"{self.show_alphabet(correct_letters, wrong_letters)}\n")
            
            print(f"{Colors.MAGENTA}{'=' * 60}{Colors.RESET}")
            
            if feedback_msg:
                print(f" {feedback_msg}")
                feedback_msg = ""
            else:
                print()

            if all(letter in correct_letters for letter in word):
                clear_screen()
                self.show_header(round_number, failures)
                # Print last updated stage
                centered_hangman = "\n".join(" " * 22 + line for line in HANGMAN_STAGES[failures].splitlines())
                print(centered_hangman)
                print(f"\n{padd_word}{self.display_word(word, correct_letters)}\n")
                type_effect("   ✨  *** ¡NIVEL SUPERADO! ***  ✨", Colors.GREEN, speed=0.08)
                print(f"   {Colors.YELLOW}+1000 PTS{Colors.RESET}\n")
                time.sleep(1.5)
                return {"word": word, "user_trys": failures, "victory": True}

            user_input = input(f" {Colors.CYAN}⌨️  INSERTE LETRA ► {Colors.RESET}").strip().lower()

            is_valid, message = self.validate_input(user_input)
            if not is_valid:
                feedback_msg = message
                continue

            letter = user_input
            if letter in correct_letters or letter in wrong_letters:
                feedback_msg = f"{Colors.YELLOW}>> ⚠️  ¡YA PULSADA!{Colors.RESET}"
                continue

            if letter in word:
                correct_letters.add(letter)
                feedback_msg = f"{Colors.GREEN}>> ✅  ¡ACIERTAS!{Colors.RESET}"
            else:
                wrong_letters.add(letter)
                failures += 1
                feedback_msg = f"{Colors.RED}>> ❌  ¡FALLAS!{Colors.RESET}"

        clear_screen()
        self.show_header(round_number, failures)
        centered_hangman = "\n".join(" " * 22 + line for line in HANGMAN_STAGES[MAX_ATTEMPTS].splitlines())
        print(centered_hangman)
        print(f"\n{padd_word}{self.display_word(word, correct_letters)}\n")
        type_effect("   💀  FIN DE LA PARTIDA", Colors.RED, speed=0.1)
        print(f"   🔐  PALABRA SECRETA: {Colors.CYAN}{word.upper()}{Colors.RESET}\n")
        time.sleep(2)
        return {"word": word, "user_trys": failures, "victory": False}

    def start_game(self):
        """
        Inicia la lógica principal de la partida completa (compuesta de 3 rondas) gestionando 
        el registro de jugador, recolección de estadísticas y el guardado final.
        """
        clear_screen()
        
        print(f"""{Colors.MAGENTA}
  ██╗  ██╗ █████╗ ███╗   ██╗ ██████╗███╗   ███╗ █████╗ ███╗   ██╗
  ██║  ██║██╔══██╗████╗  ██║██╔════╝████╗ ████║██╔══██╗████╗  ██║
  ███████║███████║██╔██╗ ██║██║  ███╗██╔████╔██║███████║██╔██╗ ██║
  ██╔══██║██╔══██║██║╚██╗██║██║   ██║██║╚██╔╝██║██╔══██║██║╚██╗██║
  ██║  ██║██║  ██║██║ ╚████║╚██████╔╝██║ ╚═╝ ██║██║  ██║██║ ╚████║
  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝
 {Colors.RESET}""")
        
        # Parpadeo de "PRESS START" emulado con type_effect
        for _ in range(2):
            print(f"\r          {Colors.YELLOW}>>> INSERTE SU NOMBRE <<<{Colors.RESET}", end="")
            time.sleep(0.5)
            print("\r                                         ", end="")
            time.sleep(0.3)
            
        print(f"\r          {Colors.YELLOW}>>> INSERTE SU NOMBRE <<<{Colors.RESET}")
        
        self.username = input(f"\n  {Colors.CYAN}JUGADOR 1: {Colors.RESET}").strip().upper()
        while not self.username:
            self.username = input(f"  {Colors.CYAN}JUGADOR 1: {Colors.RESET}").strip().upper()

        self.start_date = datetime.now()
        
        show_loading()

        for i in range(1, 4):
            result = self.play_round(i)
            if result["victory"]:
                self.total_score += 1
                
            self.rounds_info.append({
                "game_id": self.game_id,
                "word": result["word"],
                "username": self.username,
                "round_id": i,
                "user_trys": result["user_trys"],
                "victory": result["victory"]
            })

        self.end_date = datetime.now()
        self.save_results()
        self.show_final_results()

    def show_final_results(self):
        """
        Muestra la pantalla final de la partida resumiendo el historial de las rondas,
        la puntuación obtenida y el progreso general del jugador.
        """
        clear_screen()
        prestige = Hangman.get_prestige_info(self.username)
        
        # 1. Caja de Título (60 caracteres de ancho total para alineación perfecta)
        print(f"\n  {Colors.MAGENTA}╔══════════════════════════════════════════════════════════╗{Colors.RESET}")
        print(f"  {Colors.MAGENTA}║{Colors.RESET}                    {Colors.YELLOW}RESUMEN DE PARTIDA{Colors.RESET}                    {Colors.MAGENTA}║{Colors.RESET}")
        print(f"  {Colors.MAGENTA}╚══════════════════════════════════════════════════════════╝{Colors.RESET}")
        
        # 2. Identificación del Jugador
        print(f"\n   {Colors.CYAN}JUGADOR:{Colors.RESET} {Colors.WHITE}{self.username}{Colors.RESET}")
        
        # 3. Historial de Rondas
        print(f"\n   {Colors.CYAN}HISTORIAL DE RONDAS:{Colors.RESET}")
        print(f"   {Colors.MAGENTA}----------------------------------------------------------{Colors.RESET}")
        
        for round_data in self.rounds_info:
            status = f"{Colors.GREEN}[ LOGRADA  ]{Colors.RESET}" if round_data["victory"] else f"{Colors.RED}[ FALLADA  ]{Colors.RESET}"
            word_disp = f"{round_data['word'].upper():<15}"
            pts = "+1000 PTS" if round_data["victory"] else "+0 PTS"
            print(f"   RONDA {round_data['round_id']}: {status}  {word_disp}  {Colors.YELLOW}{pts}{Colors.RESET}")
            
        print(f"   {Colors.MAGENTA}----------------------------------------------------------{Colors.RESET}")

        # 4. LVL y Rango Actual (Colores consistentes con NEXT LEVEL)
        print(f"\n   {Colors.CYAN}LEVEL {prestige['level']} - {Colors.WHITE}{prestige['rank']}{Colors.RESET}")
        
        # 5. Barra de Progreso "White Premium Arcade"
        bar_segments = 12
        xp_total = prestige["xp_needed"]
        xp_current = prestige["xp_progress"]
        percent = int((xp_current / xp_total) * 100)
        filled = int((xp_current / xp_total) * bar_segments)
        
        bar_html = ""
        for i in range(bar_segments):
            if i < filled:
                bar_html += f"{Colors.WHITE}{Colors.BOLD}█ {Colors.RESET}"
            else:
                bar_html += f"{Colors.DIM}· {Colors.RESET}"
        
        # El texto del final de la barra ahora es dinámico (LEVEL + 1)
        print(f"\n   {bar_html} {Colors.WHITE}[ {percent}% ]{Colors.RESET}  {Colors.DIM}LEVEL {prestige['level'] + 1}{Colors.RESET}")
        
        # 6. Next Level Goal dinámico
        xp_left = xp_total - xp_current
        next_rank_goal = prestige['rank']
        for l in range(prestige['level'] + 1, 100):
            r = Hangman.get_tier_name(l)
            if r != prestige['rank']:
                next_rank_goal = r
                break
        
        print(f"\n   {Colors.CYAN}NEXT LEVEL - {Colors.WHITE}{next_rank_goal}{Colors.RESET}\n")

    def save_results(self):
        """
        Almacena el historial general de la partida y el detalle de cada ronda 
        en los archivos CSV correspondientes.
        """
        games_path = get_path("games.csv")
        games_exists = os.path.exists(games_path)
        with open(games_path, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if not games_exists:
                writer.writerow(["game_id", "username", "start_date", "end_date", "final_score"])
            writer.writerow([
                self.game_id, self.username,
                self.start_date.strftime("%Y-%m-%d %H:%M:%S"),
                self.end_date.strftime("%Y-%m-%d %H:%M:%S"),
                self.total_score
            ])

        rounds_path = get_path("rounds_in_games.csv")
        rounds_exists = os.path.exists(rounds_path)
        with open(rounds_path, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if not rounds_exists:
                writer.writerow(["game_id", "word", "username", "round_id", "user_trys", "victory"])
            for round_data in self.rounds_info:
                writer.writerow([
                    round_data["game_id"], round_data["word"], round_data["username"],
                    round_data["round_id"], round_data["user_trys"], round_data["victory"]
                ])
