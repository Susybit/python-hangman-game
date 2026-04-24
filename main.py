import csv
import os
import time
from hangman import Hangman, show_loading, clear_screen, Colors, get_path


def show_statistics(current_user=None):
    """
    Muestra el salón de la fama (ranking) extrayendo las puntuaciones del CSV histórico.
    
    :param current_user: Opcional. Nombre del jugador actual para resaltar su posición en la tabla.
    """
    clear_screen()
    games_path = get_path("games.csv")
    
    # Margen base para toda la tabla
    margin = "    "
    
    # Encabezado (Margen fijo)
    print(f"\n{margin}{Colors.MAGENTA}╔═════╦══════════════════╦═════╦════════════════════╦════════╗")
    print(f"{margin}║ POS ║ USUARIO          ║ LVL ║ RANGO              ║ PUNTOS ║")
    print(f"{margin}╠═════╬══════════════════╬═════╬════════════════════╬════════╣{Colors.RESET}")
    
    if not os.path.exists(games_path):
        print(f"{margin}{Colors.MAGENTA}║{Colors.RESET} --- {Colors.MAGENTA}║{Colors.RESET} SIN DATOS AÚN     {Colors.MAGENTA}║{Colors.RESET} --  {Colors.MAGENTA}║{Colors.RESET} ------------------ {Colors.MAGENTA}║{Colors.RESET} 0      {Colors.MAGENTA}║{Colors.RESET}")
    else:
        user_scores = {}
        with open(games_path, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                user = row["username"].upper()
                score = int(row["final_score"])
                user_scores[user] = user_scores.get(user, 0) + score
        
        sorted_scores = sorted(user_scores.items(), key=lambda x: x[1], reverse=True)[:10]
        
        for i, (user, score) in enumerate(sorted_scores, 1):
            prestige = Hangman.get_prestige_info(user)
            
            # Iconos de podio
            if i == 1: pos_icon = "🥇 "
            elif i == 2: pos_icon = "🥈 "
            elif i == 3: pos_icon = "🥉 "
            else: pos_icon = f"{i:02d} "
                
            # Marcador externo '>' en BLANCO y con limpieza de espacios
            is_current = False
            if current_user and user:
                is_current = user.strip().upper() == current_user.strip().upper()
            
            marker_space = f"  {Colors.WHITE}>{Colors.RESET} " if is_current else margin
            user_color = Colors.WHITE + Colors.BOLD if is_current else Colors.RESET
            
            # Formateo de datos
            user_display = f"{user[:15]}"
            rank_display = prestige['rank']
            score_val = score * 1000
            
            print(f"{marker_space}{Colors.MAGENTA}║{Colors.RESET} {pos_icon} {Colors.MAGENTA}║{Colors.RESET} ", end="")
            print(f"{user_color}{user_display:<16}{Colors.RESET} {Colors.MAGENTA}║{Colors.RESET} ", end="")
            print(f"{Colors.WHITE}{prestige['level']:^3}{Colors.RESET} {Colors.MAGENTA}║{Colors.RESET} ", end="")
            print(f"{Colors.DIM}{rank_display:<18}{Colors.RESET} {Colors.MAGENTA}║{Colors.RESET} ", end="")
            print(f"{Colors.WHITE}{score_val:>6}{Colors.RESET} {Colors.MAGENTA}║{Colors.RESET}")
            
    print(f"{margin}{Colors.MAGENTA}╚═════╩══════════════════╩═════╩════════════════════╩════════╝{Colors.RESET}")
    input(f"\n  {Colors.DIM}[ PULSA ENTER PARA VOLVER ]{Colors.RESET}")


def draw_logo():
    """
    Dibuja el logotipo principal de arte ASCII del juego en la terminal.
    """
    print(f"""{Colors.MAGENTA}
  ██╗  ██╗ █████╗ ███╗   ██╗ ██████╗███╗   ███╗ █████╗ ███╗   ██╗
  ██║  ██║██╔══██╗████╗  ██║██╔════╝████╗ ████║██╔══██╗████╗  ██║
  ███████║███████║██╔██╗ ██║██║  ███╗██╔████╔██║███████║██╔██╗ ██║
  ██╔══██║██╔══██║██║╚██╗██║██║   ██║██║╚██╔╝██║██╔══██║██║╚██╗██║
  ██║  ██║██║  ██║██║ ╚████║╚██████╔╝██║ ╚═╝ ██║██║  ██║██║ ╚████║
  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝
 {Colors.RESET}""")


def play_game():
    """
    Inicializa una nueva instancia del motor Hangman y controla el flujo del menú post-partida.
    
    :return: El nombre del jugador actual, si decide volver al menú principal, o None.
    """
    game = Hangman()
    show_loading("INICIANDO PARTIDA")
    if not game.load("words.csv"):
        input(f"\n  {Colors.DIM}[ PULSA ENTER PARA VOLVER ]{Colors.RESET}")
        return

    if not game.get_number_of_words():
        input(f"\n  {Colors.DIM}[ PULSA ENTER PARA VOLVER ]{Colors.RESET}")
        return

    game.start_game()
    
    # El progreso de XP ahora se muestra dentro de show_final_results() en hangman.py

    
    while True:
        print(f"\n   {Colors.MAGENTA}{'=' * 60}{Colors.RESET}\n")
        
        print(f"              {Colors.YELLOW}► 1. 💰  VOLVER A JUGAR (INSERT COIN){Colors.RESET}")
        print(f"              {Colors.GREEN}► 2. 🏠  VOLVER AL MENU PRINCIPAL{Colors.RESET}")
        print(f"              {Colors.RED}► 3. 🔌  SALIR DEL JUEGO{Colors.RESET}\n")
        
        post_choice = input(f"              {Colors.CYAN}🕹️  SELECCIONE ► {Colors.RESET}").strip()
        
        if post_choice == "1":
            # Si quiere volver a jugar, en vez de recursión limpia y lanza otra partida
            game = Hangman()
            show_loading("CARGANDO PARTIDA")
            if game.load("words.csv") and game.get_number_of_words():
                game.start_game()
        elif post_choice == "2":
            return game.username
        elif post_choice == "3":
            clear_screen()
            print(f"\n  {Colors.YELLOW}🔌  APAGANDO MÁQUINA...{Colors.RESET}\n")
            time.sleep(1)
            exit(0)
        else:
            print(f"\n  {Colors.RED}⚠️  ¡OPCIÓN INVÁLIDA!{Colors.RESET}")
            time.sleep(1)


def main():
    """
    Bucle principal de la aplicación que gestiona la navegación del menú inicial.
    """
    current_session_user = None
    while True:
        clear_screen()
        draw_logo()
        
        print(f"          {Colors.YELLOW}► 1. 💰  INSERTAR MONEDA (JUGAR){Colors.RESET}")
        print(f"          {Colors.GREEN}► 2. 🏆  SALÓN DE LA FAMA (RANKING){Colors.RESET}")
        print(f"          {Colors.RED}► 3. 🔌  SALIR DEL JUEGO{Colors.RESET}\n")
        
        choice = input(f"      {Colors.CYAN}🕹️  SELECCIONE ► {Colors.RESET}").strip()
        
        if choice == "1":
            user = play_game()
            if user: current_session_user = user
        elif choice == "2":
            show_statistics(current_session_user)
        elif choice == "3":
            clear_screen()
            print(f"\n  {Colors.YELLOW}🔌  APAGANDO MÁQUINA...{Colors.RESET}\n")
            time.sleep(1)
            break
        else:
            print(f"\n  {Colors.RED}⚠️  ¡OPCIÓN INVÁLIDA!{Colors.RESET}")
            time.sleep(1)


if __name__ == "__main__":
    main()
