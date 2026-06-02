# 🇵🇪 Ruta Mínima Perú — Algoritmo de Dijkstra + Django + Google Maps

## ¿Qué hace este proyecto?
Calcula la **ruta más corta** entre capitales de departamentos del Perú
usando el **Algoritmo de Dijkstra** con distancias Haversine (km reales).
El camino óptimo se dibuja en Google Maps con flechas animadas.

---

## 📁 Estructura
```
dijkstra_peru/
├── manage.py
├── requirements.txt
├── dijkstra_peru/
│   ├── settings.py      ← ⚠️ Pon tu API Key aquí
│   └── urls.py
└── dijkstra_app/
    ├── dijkstra.py      ← Algoritmo + datos de capitales
    ├── views.py
    ├── urls.py
    └── templates/dijkstra_app/index.html
```

---

## 🚀 Instalación y ejecución

```bash
# 1. Crear entorno virtual
python -m venv venv
source venv/bin/activate       # Linux/Mac
venv\Scripts\activate          # Windows

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar tu API Key de Google Maps
# Edita dijkstra_peru/settings.py y reemplaza:
# GOOGLE_MAPS_API_KEY = 'TU_API_KEY_AQUI'

# 4. Ejecutar
python manage.py runserver

# 5. Abrir en navegador
# http://127.0.0.1:8000
```

---

## 🗺️ Obtener API Key de Google Maps

1. Ve a https://console.cloud.google.com/
2. Crea un proyecto
3. Activa la API: **Maps JavaScript API**
4. Genera una clave en "Credenciales"
5. Pégala en `settings.py`

---

## ⚙️ Cómo funciona

### Grafo
- **Nodos**: 25 capitales de departamentos del Perú
- **Aristas**: Conexiones basadas en fronteras terrestres reales
- **Pesos**: Distancia en km calculada con fórmula de Haversine

### Algoritmo de Dijkstra
```
1. Inicializar distancias: origen=0, resto=∞
2. Cola de prioridad (min-heap)
3. Por cada nodo extraído:
   - Si es el destino → terminar
   - Para cada vecino: actualizar distancia si es menor
4. Reconstruir camino desde previos[]
```

### Endpoints
| Ruta        | Método | Descripción                          |
|-------------|--------|--------------------------------------|
| `/`         | GET    | Interfaz principal con mapa          |
| `/calcular/`| POST   | Calcula ruta Dijkstra (JSON API)     |

### API POST /calcular/
**Request:**
```json
{ "origen": "Puno", "destino": "Lima" }
```
**Response:**
```json
{
  "distancia_km": 847.32,
  "camino": ["Puno", "Cusco", "Junín", "Lima"],
  "ruta_coords": [
    { "departamento": "Puno", "capital": "Puno", "lat": -15.84, "lng": -70.02 },
    ...
  ],
  "pasos": 3
}
```
