import pygame
import math 
import random

# Setup de Pygame con ventana más grande
ANCHO_VENTANA = 1000
ALTO_VENTANA = 800
pygame.init()
screen = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
clock = pygame.time.Clock()
running = True
dt = 0
radio_vertice = 20
mensaje = ""
fuente = pygame.font.Font(None, 25) 
fuente_grande = pygame.font.Font(None, 36)
fuente_mediana = pygame.font.Font(None, 28)
player_pos = pygame.Vector2(screen.get_width() / 2, screen.get_height() / 2)
mx, my = 0, 0

# Variables del juego Wumpus
niveles = 2
habitaciones_por_nivel = [5, 10]
conexiones = {}
wumpus_pos = None
pozos = []
murcielagos = []
oro_pos = None
jugador_pos = [0, 0]
flechas = 3
percepciones = []
estado_juego = "Reglas"
mostrar_reglas = True
habitaciones_visitadas = set()

# Función para crear polígonos (centrados en el área del mapa)
def shape_poligon(lados, centro_x, centro_y, radio):
    puntos = []
    for i in range(lados):
        angulo = 2 * math.pi * i / lados - math.pi / 2
        x = centro_x + radio * math.cos(angulo)
        y = centro_y + radio * math.sin(angulo)
        puntos.append((x, y))
    return puntos

# Inicialización del juego
def inicializar_juego():
    global wumpus_pos, pozos, murcielagos, oro_pos, jugador_pos, flechas, conexiones, percepciones, estado_juego, mostrar_reglas, habitaciones_visitadas
    
    wumpus_pos = [random.randint(0, niveles-1), random.randint(0, habitaciones_por_nivel[1]-1)]
    while wumpus_pos[0] == 0 and wumpus_pos[1] == 0:
        wumpus_pos = [random.randint(0, niveles-1), random.randint(0, habitaciones_por_nivel[1]-1)]
    
    pozos = []
    intentos = 0
    while len(pozos) < 2 and intentos < 100:
        nivel = random.randint(0, niveles-1)
        hab = random.randint(0, habitaciones_por_nivel[nivel]-1)
        pos = [nivel, hab]
        if pos != [0, 0] and pos != wumpus_pos and pos not in pozos:
            pozos.append(pos)
        intentos += 1
    
    murcielagos = []
    intentos = 0
    while len(murcielagos) < 2 and intentos < 100:
        nivel = random.randint(0, niveles-1)
        hab = random.randint(0, habitaciones_por_nivel[nivel]-1)
        pos = [nivel, hab]
        if (pos != [0, 0] and pos != wumpus_pos and 
            pos not in pozos and pos not in murcielagos):
            murcielagos.append(pos)
        intentos += 1
    
    oro_pos = [random.randint(0, niveles-1), random.randint(0, habitaciones_por_nivel[1]-1)]
    intentos = 0
    while (oro_pos == [0, 0] or oro_pos == wumpus_pos or 
           oro_pos in pozos or oro_pos in murcielagos) and intentos < 100:
        oro_pos = [random.randint(0, niveles-1), random.randint(0, habitaciones_por_nivel[1]-1)]
        intentos += 1
    
    jugador_pos = [0, 0]
    flechas = 3
    percepciones = []
    habitaciones_visitadas = set()
    habitaciones_visitadas.add(tuple(jugador_pos))
    estado_juego = "Jugando"
    mostrar_reglas = False
    
    establecer_conexiones()
    percepciones = obtener_percepciones()
    mensaje = "Haz click en los vértices conectados para moverte"

def establecer_conexiones():
    global conexiones
    conexiones = {}
    
    for i in range(habitaciones_por_nivel[0]):
        conexiones[(0, i)] = []
        conexiones[(0, i)].append((0, (i-1) % habitaciones_por_nivel[0]))
        conexiones[(0, i)].append((0, (i+1) % habitaciones_por_nivel[0]))
        conexiones[(0, i)].append((1, i*2))
    
    for i in range(habitaciones_por_nivel[1]):
        conexiones[(1, i)] = []
        conexiones[(1, i)].append((1, (i-1) % habitaciones_por_nivel[1]))
        conexiones[(1, i)].append((1, (i+1) % habitaciones_por_nivel[1]))
        if i % 2 == 0:
            conexiones[(1, i)].append((0, i//2))

def obtener_percepciones():
    percepciones = []
    nivel, hab = jugador_pos
    
    if wumpus_pos:
        wumpus_cerca = False
        for conexion in conexiones.get((nivel, hab), []):
            if conexion == tuple(wumpus_pos):
                wumpus_cerca = True
                break
        if wumpus_cerca:
            percepciones.append("💀 Hueles un hedor terrible")
    
    pozo_cerca = False
    for conexion in conexiones.get((nivel, hab), []):
        if list(conexion) in pozos:
            pozo_cerca = True
            break
    if pozo_cerca:
        percepciones.append("💨 Sientes una brisa")
    
    if oro_pos and jugador_pos == oro_pos:
        percepciones.append("✨ Ves un resplandor dorado")
    
    murcielagos_cerca = False
    for conexion in conexiones.get((nivel, hab), []):
        if list(conexion) in murcielagos:
            murcielagos_cerca = True
            break
    if murcielagos_cerca:
        percepciones.append("🦇 Escuchas un zumbido")
    
    return percepciones

def encontrar_murcielago():
    global jugador_pos, mensaje, habitaciones_visitadas
    
    if jugador_pos in murcielagos:
        mensaje = "¡Unos murciélagos te agarran y te llevan a otra habitación!"
        
        habitaciones_disponibles = []
        for nivel in range(niveles):
            for hab in range(habitaciones_por_nivel[nivel]):
                if [nivel, hab] != jugador_pos:
                    habitaciones_disponibles.append([nivel, hab])
        
        if habitaciones_disponibles:
            jugador_pos = random.choice(habitaciones_disponibles)
            habitaciones_visitadas.add(tuple(jugador_pos))
            
            if jugador_pos in pozos:
                mensaje = "¡Los murciélagos te llevaron directo a un pozo! Game Over"
                inicializar_juego()
                return False
            
            if wumpus_pos and jugador_pos == wumpus_pos:
                mensaje = "¡Los murciélagos te llevaron directo al Wumpus! Game Over"
                inicializar_juego()
                return False
        
        return True
    
    return False

def mover_jugador(destino):
    global jugador_pos, mensaje, percepciones, estado_juego, habitaciones_visitadas
    
    if tuple(destino) in conexiones.get(tuple(jugador_pos), []):
        jugador_pos = destino
        habitaciones_visitadas.add(tuple(jugador_pos))
        
        if encontrar_murcielago():
            percepciones = obtener_percepciones()
            return True
        
        if jugador_pos in pozos:
            mensaje = "¡Caíste en un pozo! Game Over"
            inicializar_juego()
            return False
        
        if wumpus_pos and jugador_pos == wumpus_pos:
            mensaje = "¡El Wumpus te ha comido! Game Over"
            inicializar_juego()
            return False
        
        if oro_pos and jugador_pos == oro_pos:
            mensaje = "¡Encontraste el oro! Regresa a la entrada para ganar"
        
        if jugador_pos == [0, 0] and oro_pos is None:
            mensaje = "¡Felicidades! Has ganado el juego"
            estado_juego = "Ganaste"
            
        percepciones = obtener_percepciones()
        return True
    else:
        mensaje = "Movimiento no válido - Solo puedes moverte a habitaciones conectadas"
        return False

def disparar_flecha(direccion):
    global flechas, wumpus_pos, mensaje, percepciones
    
    if flechas <= 0:
        mensaje = "No te quedan flechas"
        return
    
    flechas -= 1
    hab_actual = jugador_pos.copy()
    
    for _ in range(3):
        if tuple(direccion) in conexiones.get(tuple(hab_actual), []):
            hab_actual = list(direccion)
            
            if wumpus_pos and hab_actual == wumpus_pos:
                mensaje = "¡Escuchas un grito terrible! Has matado al Wumpus"
                wumpus_pos = None
                percepciones = obtener_percepciones()
                return
        else:
            break
    
    mensaje = "La flecha no golpeó nada"

def determinar_direccion_disparo():
    nivel, hab = jugador_pos
    if nivel == 0:
        return (0, (hab + 1) % habitaciones_por_nivel[0])
    else:
        return (1, (hab + 1) % habitaciones_por_nivel[1])

def obtener_posicion_visual(nivel, hab):
    # Centro del área del mapa (no de toda la ventana)
    centro_x = 350  # Mitad del ancho del área del mapa
    centro_y = ALTO_VENTANA // 2
    pentagono = shape_poligon(5, centro_x, centro_y, 160)
    decagono = shape_poligon(10, centro_x, centro_y, 320)
    
    if nivel == 0:
        return pentagono[hab % len(pentagono)]
    else:
        return decagono[hab % len(decagono)]

def obtener_habitacion_desde_posicion(x, y):
    centro_x = 350
    centro_y = ALTO_VENTANA // 2
    pentagono = shape_poligon(5, centro_x, centro_y, 160)
    decagono = shape_poligon(10, centro_x, centro_y, 320)
    
    # Verificar pentágono
    for i, vertice in enumerate(pentagono):
        if math.hypot(x - vertice[0], y - vertice[1]) <= radio_vertice:
            return [0, i]
    
    # Verificar decágono (solo vértices pares)
    for i, vertice in enumerate(decagono):
        if i % 2 == 0 and math.hypot(x - vertice[0], y - vertice[1]) <= radio_vertice:
            return [1, i]
    
    return None

def dibujar_reglas():
    screen.fill((20, 20, 50))
    
    # Título
    titulo = fuente_grande.render("🎯 JUEGO DEL WUMPUS 🎯", True, (255, 215, 0))
    screen.blit(titulo, (ANCHO_VENTANA // 2 - 150, 30))
    
    # Reglas con emojis y colores
    reglas = [
        "OBJETIVO: Encontrar el oro y regresar a la entrada segura",
        "",
        "👹 WUMPUS - Te mata si entras en su habitación",
        "   💀 HEDOR - Indica que el Wumpus está cerca",
        "",
        "🕳️ POZOS - Te matan si caes en ellos",
        "   💨 BRISA - Indica que hay un pozo cerca",
        "",
        "🦇 MURCIÉLAGOS - Te teletransportan a otra habitación",
        "   🔊 ZUMBIDO - Indica que hay murciélagos cerca",
        "",
        "💰 ORO - Objetivo que debes recolectar",
        "   ✨ RESPLANDOR - Indica que el oro está aquí",
        "",
        "🎮 CONTROLES:",
        "   🖱️ CLICK en vértices - Moverse entre habitaciones",
        "   🎯 F - Disparar flecha (solo 3 disponibles)",
        "   💰 G - Agarrar el oro",
        "   🔄 R - Reiniciar juego",
        "",
        "📍 Solo ves las habitaciones que has visitado",
        "❓ Los peligros se revelan solo por sus pistas",
        "",
        "Presiona ESPACIO para comenzar la aventura!"
    ]
    
    y_pos = 80
    for i, regla in enumerate(reglas):
        color = (200, 200, 255) if any(x in regla for x in ["👹", "🕳️", "🦇", "💰"]) else (150, 150, 255)
        color = (255, 255, 150) if "OBJETIVO" in regla else color
        color = (150, 255, 150) if "CONTROLES" in regla else color
        
        texto = fuente_mediana.render(regla, True, color)
        screen.blit(texto, (50, y_pos))
        y_offset += 28

def dibujar_mapa():
    centro_x = 350  # Centro del área del mapa
    centro_y = ALTO_VENTANA // 2
    pentagono = shape_poligon(5, centro_x, centro_y, 160)
    decagono = shape_poligon(10, centro_x, centro_y, 320)
    
    # Dibujar conexiones entre habitaciones visitadas
    for habitacion in habitaciones_visitadas:
        nivel, hab = habitacion
        pos_actual = obtener_posicion_visual(nivel, hab)
        
        for conexion in conexiones.get(habitacion, []):
            if conexion in habitaciones_visitadas:
                pos_conexion = obtener_posicion_visual(conexion[0], conexion[1])
                pygame.draw.line(screen, (80, 80, 120), pos_actual, pos_conexion, 3)
    
    # Dibujar polígonos de fondo
    pygame.draw.polygon(screen, (60, 60, 100), pentagono, 3)
    pygame.draw.polygon(screen, (60, 60, 100), decagono, 3)
    
    # Dibujar vértices (solo los visitados y conectados)
    for i in range(len(pentagono)):
        color = (200, 200, 255) if (0, i) in habitaciones_visitadas else (80, 80, 120)
        pygame.draw.circle(screen, color, pentagono[i], radio_vertice)
    
    for i in range(len(decagono)):
        if i % 2 == 0:
            color = (200, 200, 255) if (1, i) in habitaciones_visitadas else (80, 80, 120)
            pygame.draw.circle(screen, color, decagono[i], radio_vertice)
    
    # Dibujar elementos del juego (solo en habitaciones visitadas)
    if wumpus_pos and tuple(wumpus_pos) in habitaciones_visitadas:
        nivel, hab = wumpus_pos
        pos = obtener_posicion_visual(nivel, hab)
        pygame.draw.circle(screen, (180, 0, 180), pos, 15)  # Wumpus visible
    
    for pozo in pozos:
        if tuple(pozo) in habitaciones_visitadas:
            nivel, hab = pozo
            pos = obtener_posicion_visual(nivel, hab)
            pygame.draw.circle(screen, (100, 100, 100), pos, 12)  # Pozo visible
    
    for murcielago in murcielagos:
        if tuple(murcielago) in habitaciones_visitadas:
            nivel, hab = murcielago
            pos = obtener_posicion_visual(nivel, hab)
            pygame.draw.circle(screen, (139, 69, 19), pos, 10)  # Murciélago visible
    
    if oro_pos and tuple(oro_pos) in habitaciones_visitadas:
        nivel, hab = oro_pos
        pos = obtener_posicion_visual(nivel, hab)
        pygame.draw.circle(screen, (255, 215, 0), pos, 10)  # Oro visible
    
    # Dibujar jugador (siempre visible)
    nivel, hab = jugador_pos
    pos = obtener_posicion_visual(nivel, hab)
    pygame.draw.circle(screen, (0, 255, 0), pos, 18)  # Jugador
    pygame.draw.circle(screen, (0, 200, 0), pos, 15, 2)  # Borde del jugador

# Inicializar el juego
inicializar_juego()

# Bucle principal del juego
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if estado_juego == "Jugando":
                mx, my = event.pos
                habitacion_destino = obtener_habitacion_desde_posicion(mx, my)
                if habitacion_destino:
                    mover_jugador(habitacion_destino)
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and mostrar_reglas:
                estado_juego = "Jugando"
                mostrar_reglas = False
                inicializar_juego()
            
            if estado_juego == "Jugando":
                if event.key == pygame.K_f:
                    direccion = determinar_direccion_disparo()
                    disparar_flecha(direccion)
                if event.key == pygame.K_g:
                    if oro_pos and jugador_pos == oro_pos:
                        mensaje = "¡Has agarrado el oro! Regresa a la entrada"
                        oro_pos = None
                        if jugador_pos == [0, 0]:
                            mensaje = "¡Felicidades! Has ganado el juego"
                            estado_juego = "Ganaste"
                    else:
                        mensaje = "No hay oro aquí"
                if event.key == pygame.K_r:
                    inicializar_juego()
            elif estado_juego == "Ganaste":
                if event.key == pygame.K_r:
                    inicializar_juego()

    screen.fill((30, 30, 60))  # Fondo azul oscuro
    
    if mostrar_reglas:
        dibujar_reglas()
    else:
        # Dibujar el mapa en el lado izquierdo
        dibujar_mapa()
        
        # Panel de información lateral (derecho)
        panel_x = 700  # Comienza después del mapa
        panel_ancho = ANCHO_VENTANA - panel_x - 10
        
        pygame.draw.rect(screen, (40, 40, 80), (panel_x, 10, panel_ancho, ALTO_VENTANA - 20), border_radius=10)
        pygame.draw.rect(screen, (60, 60, 100), (panel_x, 10, panel_ancho, ALTO_VENTANA - 20), 3, border_radius=10)
        
        # Título del panel
        titulo_panel = fuente_mediana.render("ESTADO ACTUAL", True, (255, 255, 150))
        screen.blit(titulo_panel, (panel_x + 20, 25))
        
        # Información del jugador
        text_pos = fuente.render(f"Posición: N{jugador_pos[0]}-H{jugador_pos[1]}", True, (200, 255, 200))
        screen.blit(text_pos, (panel_x + 20, 70))
        
        text_flechas = fuente.render(f"🏹 Flechas: {flechas}/3", True, (200, 200, 255))
        screen.blit(text_flechas, (panel_x + 20, 100))
        
        # Percepciones
        y_offset = 140
        titulo_perc = fuente_mediana.render("PERCEPCIONES:", True, (255, 200, 100))
        screen.blit(titulo_perc, (panel_x + 20, y_offset))
        y_offset += 30
        
        if percepciones:
            for percepcion in percepciones:
                text = fuente.render(percepcion, True, (255, 255, 150))
                screen.blit(text, (panel_x + 20, y_offset))
                y_offset += 25
        else:
            text = fuente.render("No hay percepciones", True, (150, 150, 200))
            screen.blit(text, (panel_x + 20, y_offset))
            y_offset += 25
        
        # Leyenda
        y_offset += 20
        titulo_leyenda = fuente_mediana.render("LEYENDA:", True, (200, 200, 255))
        screen.blit(titulo_leyenda, (panel_x + 20, y_offset))
        y_offset += 30
        
        leyenda = [
            "🟢 Tú (Jugador)",
            "🟣 Wumpus (solo si visto)",
            "⚫ Pozo (solo si visto)",
            "🟤 Murciélago (solo si visto)",
            "🟡 Oro (solo si visto)",
            "⚪ Habitación visitada",
            "🔘 Habitación no visitada"
        ]
        
        for item in leyenda:
            text = fuente.render(item, True, (200, 200, 200))
            screen.blit(text, (panel_x + 20, y_offset))
            y_offset += 25
        
        # Mensaje del juego (en la parte inferior del mapa)
        if mensaje:
            pygame.draw.rect(screen, (80, 0, 0), (10, ALTO_VENTANA - 40, 680, 30), border_radius=5)
            text_mensaje = fuente.render(mensaje, True, (255, 150, 150))
            screen.blit(text_mensaje, (20, ALTO_VENTANA - 35))
        
        # Instrucciones (sobre el mensaje)
        instrucciones = "Click: Moverse | F: Disparar | G: Agarrar | R: Reiniciar"
        text_inst = fuente.render(instrucciones, True, (180, 180, 255))
        screen.blit(text_inst, (10, ALTO_VENTANA - 70))
        
        # Victoria (centrado en el mapa)
        if estado_juego == "Ganaste":
            pygame.draw.rect(screen, (0, 100, 0), (150, 300, 500, 100), border_radius=15)
            text_ganaste = fuente_grande.render("¡HAS GANADO! 🏆", True, (255, 255, 150))
            screen.blit(text_ganaste, (ANCHO_VENTANA // 2 - 100, 320))
            text_reinicio = fuente.render("Presiona R para jugar de nuevo", True, (200, 255, 200))
            screen.blit(text_reinicio, (ANCHO_VENTANA // 2 - 120, 360))

    pygame.display.flip()
    dt = clock.tick(60) / 1000

pygame.quit()