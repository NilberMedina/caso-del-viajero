
import random
import math
import time
 
 
# ══════════════════════════════════════════════════════
#  DISTANCIA HAVERSINE  (igual que en dijkstra.py)
# ══════════════════════════════════════════════════════
 
def haversine(lat1, lng1, lat2, lng2):
    """Distancia en km entre dos coordenadas geográficas."""
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
 
 
# ══════════════════════════════════════════════════════
#  MATRIZ DE DISTANCIAS
# ══════════════════════════════════════════════════════
 
def construir_matriz(capitales: dict) -> dict:
    """
    Construye la matriz de distancias haversine entre todas
    las capitales seleccionadas.
 
    Args:
        capitales: dict {nombre: {"lat": float, "lng": float, ...}}
 
    Returns:
        dict {nombre1: {nombre2: distancia_km}}
    """
    nombres = list(capitales.keys())
    matriz = {c: {} for c in nombres}
    for i, c1 in enumerate(nombres):
        for c2 in nombres:
            if c1 == c2:
                matriz[c1][c2] = 0.0
            else:
                matriz[c1][c2] = haversine(
                    capitales[c1]["lat"], capitales[c1]["lng"],
                    capitales[c2]["lat"], capitales[c2]["lng"],
                )
    return matriz
 
 
# ══════════════════════════════════════════════════════
#  FITNESS Y DISTANCIA DE RUTA
# ══════════════════════════════════════════════════════
 
def distancia_ruta(ruta: list, matriz: dict) -> float:
    """Distancia total del ciclo (incluyendo regreso al origen)."""
    total = 0.0
    n = len(ruta)
    for i in range(n - 1):
        total += matriz[ruta[i]][ruta[i + 1]]
    total += matriz[ruta[-1]][ruta[0]]  # cierre del ciclo
    return total
 
 
def fitness(ruta: list, matriz: dict) -> float:
    """Mayor fitness = menor distancia."""
    d = distancia_ruta(ruta, matriz)
    return 1.0 / d if d > 0 else 0.0
 
 
# ══════════════════════════════════════════════════════
#  POBLACIÓN INICIAL
# ══════════════════════════════════════════════════════
 
def crear_individuo(ciudades: list) -> list:
    ind = ciudades[:]
    random.shuffle(ind)
    return ind
 
 
def crear_poblacion(ciudades: list, tamano: int) -> list:
    return [crear_individuo(ciudades) for _ in range(tamano)]
 
 
# ══════════════════════════════════════════════════════
#  SELECCIÓN: TORNEO
# ══════════════════════════════════════════════════════
 
def seleccion_torneo(poblacion: list, matriz: dict, k: int = 5) -> list:
    participantes = random.sample(poblacion, min(k, len(poblacion)))
    return min(participantes, key=lambda ind: distancia_ruta(ind, matriz))
 
 
# ══════════════════════════════════════════════════════
#  CRUCE: ORDER CROSSOVER (OX)
# ══════════════════════════════════════════════════════
 
def cruce_ox(p1: list, p2: list) -> tuple:
    """
    Order Crossover preserva el orden relativo de los genes.
    Retorna dos hijos válidos (sin ciudades repetidas).
    """
    n = len(p1)
    a, b = sorted(random.sample(range(n), 2))
 
    def hijo(padre_a, padre_b):
        segmento = padre_a[a: b + 1]
        resto = [g for g in padre_b if g not in segmento]
        return resto[:a] + segmento + resto[a:]
 
    return hijo(p1, p2), hijo(p2, p1)
 
 
# ══════════════════════════════════════════════════════
#  MUTACIÓN
# ══════════════════════════════════════════════════════
 
def mutacion_swap(individuo: list) -> list:
    """Intercambia dos ciudades al azar."""
    ind = individuo[:]
    i, j = random.sample(range(len(ind)), 2)
    ind[i], ind[j] = ind[j], ind[i]
    return ind
 
 
def mutacion_inversion(individuo: list) -> list:
    """Invierte un segmento (equivale a un 2-opt local)."""
    ind = individuo[:]
    i, j = sorted(random.sample(range(len(ind)), 2))
    ind[i: j + 1] = ind[i: j + 1][::-1]
    return ind
 
 
# ══════════════════════════════════════════════════════
#  ALGORITMO GENÉTICO PRINCIPAL
# ══════════════════════════════════════════════════════
 
def ejecutar_ag(
    capitales: dict,
    ciudades_seleccionadas: list = None,
    tamano_poblacion: int = 120,
    num_generaciones: int = 600,
    tasa_cruce: float = 0.85,
    tasa_mutacion: float = 0.15,
    semilla: int = None,
) -> dict:
    """
    Ejecuta el Algoritmo Genético para el TSP.
 
    Args:
        capitales:             dict completo de CAPITALES de dijkstra.py
        ciudades_seleccionadas: lista de nombres a incluir en el tour
                                (None = todas las capitales)
        tamano_poblacion:      individuos por generación
        num_generaciones:      iteraciones del AG
        tasa_cruce:            probabilidad de cruce (0-1)
        tasa_mutacion:         probabilidad de mutación (0-1)
        semilla:               semilla aleatoria para reproducibilidad
 
    Returns:
        {
          "mejor_ruta":       [str, ...],   # lista de nombres ordenados
          "distancia_total":  float,         # km del ciclo completo
          "ruta_coords":      [             # para Google Maps
              {"departamento": str, "capital": str, "lat": float, "lng": float},
              ...
          ],
          "tramos":           [             # detalle de cada tramo
              {"de": str, "a": str, "distancia_km": float},
              ...
          ],
          "historial":        [float, ...], # mejor distancia por generación
          "tiempo_seg":       float,
          "generaciones":     int,
          "poblacion":        int,
        }
    """
    if semilla is not None:
        random.seed(semilla)
 
    t0 = time.time()
 
    # Ciudades a recorrer
    if ciudades_seleccionadas:
        caps = {c: capitales[c] for c in ciudades_seleccionadas if c in capitales}
    else:
        caps = capitales
 
    ciudades = list(caps.keys())
 
    if len(ciudades) < 3:
        raise ValueError("Se necesitan al menos 3 ciudades para el TSP.")
 
    # Matriz de distancias haversine
    matriz = construir_matriz(caps)
 
    # Población inicial
    poblacion = crear_poblacion(ciudades, tamano_poblacion)
 
    mejor = min(poblacion, key=lambda ind: distancia_ruta(ind, matriz))
    mejor_dist = distancia_ruta(mejor, matriz)
    historial = []
 
    for gen in range(num_generaciones):
        nueva_pob = [mejor[:]]  # elitismo
 
        while len(nueva_pob) < tamano_poblacion:
            p1 = seleccion_torneo(poblacion, matriz)
            p2 = seleccion_torneo(poblacion, matriz)
 
            if random.random() < tasa_cruce:
                h1, h2 = cruce_ox(p1, p2)
            else:
                h1, h2 = p1[:], p2[:]
 
            if random.random() < tasa_mutacion:
                h1 = mutacion_swap(h1)
            if random.random() < tasa_mutacion:
                h2 = mutacion_inversion(h2)
 
            nueva_pob.extend([h1, h2])
 
        poblacion = nueva_pob[:tamano_poblacion]
 
        candidato = min(poblacion, key=lambda ind: distancia_ruta(ind, matriz))
        dist_cand = distancia_ruta(candidato, matriz)
        if dist_cand < mejor_dist:
            mejor = candidato[:]
            mejor_dist = dist_cand
 
        historial.append(round(mejor_dist, 2))
 
    tiempo = round(time.time() - t0, 2)
 
    # ── Construir ruta_coords (mismo formato que Dijkstra) ──
    ruta_coords = []
    for nombre in mejor:
        info = caps[nombre]
        ruta_coords.append({
            "departamento": nombre,
            "capital":      info.get("capital", nombre),
            "lat":          info["lat"],
            "lng":          info["lng"],
        })
    # Cerrar el ciclo en coords (para dibujar la flecha de regreso)
    ruta_coords.append(ruta_coords[0])
 
    # ── Detalle de tramos ──
    tramos = []
    ruta_ciclo = mejor + [mejor[0]]
    for i in range(len(ruta_ciclo) - 1):
        de = ruta_ciclo[i]
        a  = ruta_ciclo[i + 1]
        tramos.append({
            "de": de,
            "a":  a,
            "distancia_km": round(matriz[de][a], 2),
        })
 
    return {
        "mejor_ruta":      mejor,
        "distancia_total": round(mejor_dist, 2),
        "ruta_coords":     ruta_coords,
        "tramos":          tramos,
        "historial":       historial,
        "tiempo_seg":      tiempo,
        "generaciones":    num_generaciones,
        "poblacion":       tamano_poblacion,
    }