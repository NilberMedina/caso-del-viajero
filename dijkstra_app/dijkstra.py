import heapq
import math

# ============================================================
#  CAPITALES DE DEPARTAMENTOS DEL PERU (lat, lng)
# ============================================================
CAPITALES = {
    "Amazonas":     {"capital": "Chachapoyas", "lat": -6.2297,  "lng": -77.8697},
    "Áncash":       {"capital": "Huaraz",       "lat": -9.5274,  "lng": -77.5282},
    "Apurímac":     {"capital": "Abancay",      "lat": -13.6388, "lng": -72.8810},
    "Arequipa":     {"capital": "Arequipa",     "lat": -16.4090, "lng": -71.5375},
    "Ayacucho":     {"capital": "Ayacucho",     "lat": -13.1588, "lng": -74.2236},
    "Cajamarca":    {"capital": "Cajamarca",    "lat": -7.1645,  "lng": -78.5001},
    "Callao":       {"capital": "Callao",       "lat": -12.0565, "lng": -77.1185},
    "Cusco":        {"capital": "Cusco",        "lat": -13.5319, "lng": -71.9675},
    "Huancavelica": {"capital": "Huancavelica", "lat": -12.7867, "lng": -74.9763},
    "Huánuco":      {"capital": "Huánuco",      "lat": -9.9306,  "lng": -76.2422},
    "Ica":          {"capital": "Ica",          "lat": -14.0755, "lng": -75.7356},
    "Junín":        {"capital": "Huancayo",     "lat": -12.0651, "lng": -75.2049},
    "La Libertad":  {"capital": "Trujillo",     "lat": -8.1116,  "lng": -79.0287},
    "Lambayeque":   {"capital": "Chiclayo",     "lat": -6.7714,  "lng": -79.8409},
    "Lima":         {"capital": "Lima",         "lat": -12.0464, "lng": -77.0428},
    "Loreto":       {"capital": "Iquitos",      "lat": -3.7437,  "lng": -73.2516},
    "Madre de Dios":{"capital": "Puerto Maldonado","lat":-12.5933,"lng": -69.1891},
    "Moquegua":     {"capital": "Moquegua",     "lat": -17.1939, "lng": -70.9356},
    "Pasco":        {"capital": "Cerro de Pasco","lat":-10.6860, "lng": -76.2574},
    "Piura":        {"capital": "Piura",        "lat": -5.1945,  "lng": -80.6328},
    "Puno":         {"capital": "Puno",         "lat": -15.8402, "lng": -70.0219},
    "San Martín":   {"capital": "Moyobamba",    "lat": -6.0340,  "lng": -76.9724},
    "Tacna":        {"capital": "Tacna",        "lat": -18.0146, "lng": -70.2536},
    "Tumbes":       {"capital": "Tumbes",       "lat": -3.5669,  "lng": -80.4515},
    "Ucayali":      {"capital": "Pucallpa",     "lat": -8.3791,  "lng": -74.5539},
}

# ============================================================
#  CONEXIONES ENTRE DEPARTAMENTOS (grafo basado en fronteras
#  terrestres reales del Perú)
# ============================================================
CONEXIONES = [
    ("Tumbes",      "Piura"),
    ("Piura",       "Lambayeque"),
    ("Piura",       "Cajamarca"),
    ("Lambayeque",  "Cajamarca"),
    ("Lambayeque",  "La Libertad"),
    ("Cajamarca",   "La Libertad"),
    ("Cajamarca",   "Amazonas"),
    ("Cajamarca",   "San Martín"),
    ("Amazonas",    "San Martín"),
    ("Amazonas",    "Loreto"),
    ("San Martín",  "Loreto"),
    ("San Martín",  "Huánuco"),
    ("La Libertad", "Áncash"),
    ("La Libertad", "Huánuco"),
    ("Áncash",      "Huánuco"),
    ("Áncash",      "Lima"),
    ("Huánuco",     "Pasco"),
    ("Huánuco",     "Ucayali"),
    ("Loreto",      "Ucayali"),
    ("Pasco",       "Junín"),
    ("Pasco",       "Lima"),
    ("Pasco",       "Ucayali"),
    ("Lima",        "Callao"),
    ("Lima",        "Ica"),
    ("Lima",        "Junín"),
    ("Lima",        "Huancavelica"),
    ("Junín",       "Huancavelica"),
    ("Junín",       "Cusco"),
    ("Junín",       "Ayacucho"),
    ("Junín",       "Ucayali"),
    ("Ucayali",     "Madre de Dios"),
    ("Ucayali",     "Cusco"),
    ("Ica",         "Ayacucho"),
    ("Ica",         "Arequipa"),
    ("Ica",         "Huancavelica"),
    ("Huancavelica","Ayacucho"),
    ("Ayacucho",    "Apurímac"),
    ("Ayacucho",    "Cusco"),
    ("Apurímac",    "Cusco"),
    ("Apurímac",    "Arequipa"),
    ("Cusco",       "Puno"),
    ("Cusco",       "Madre de Dios"),
    ("Cusco",       "Arequipa"),
    ("Arequipa",    "Puno"),
    ("Arequipa",    "Moquegua"),
    ("Puno",        "Moquegua"),
    ("Puno",        "Madre de Dios"),
    ("Moquegua",    "Tacna"),
]


def haversine_km(lat1, lng1, lat2, lng2):
    """Distancia en km entre dos coordenadas usando fórmula de Haversine."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi  = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def build_graph():
    """Construye el grafo ponderado con distancias reales (Haversine)."""
    graph = {dept: {} for dept in CAPITALES}
    for a, b in CONEXIONES:
        ca, cb = CAPITALES[a], CAPITALES[b]
        dist = round(haversine_km(ca["lat"], ca["lng"], cb["lat"], cb["lng"]), 2)
        graph[a][b] = dist
        graph[b][a] = dist
    return graph


def dijkstra(origen, destino):
    """
    Retorna (distancia_total_km, [lista_de_departamentos_en_el_camino])
    o (None, []) si no hay camino.
    """
    graph = build_graph()

    distancias = {dept: float('inf') for dept in graph}
    distancias[origen] = 0
    previos = {dept: None for dept in graph}
    heap = [(0, origen)]

    while heap:
        dist_actual, nodo = heapq.heappop(heap)
        if dist_actual > distancias[nodo]:
            continue
        if nodo == destino:
            break
        for vecino, peso in graph[nodo].items():
            nueva_dist = distancias[nodo] + peso
            if nueva_dist < distancias[vecino]:
                distancias[vecino] = nueva_dist
                previos[vecino] = nodo
                heapq.heappush(heap, (nueva_dist, vecino))

    if distancias[destino] == float('inf'):
        return None, []

    # Reconstruir camino
    camino = []
    nodo = destino
    while nodo is not None:
        camino.append(nodo)
        nodo = previos[nodo]
    camino.reverse()

    return round(distancias[destino], 2), camino
