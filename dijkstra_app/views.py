import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
 
from .dijkstra import dijkstra, CAPITALES          # tu código original
from .algoritmo_genetico import ejecutar_ag         # nuevo módulo AG
 
 
# ─────────────────────────────────────────────
#  VISTA PRINCIPAL
# ─────────────────────────────────────────────
 
def index(request):
    """Renderiza el mapa con ambos modos disponibles."""
    context = {
        "google_maps_key": settings.GOOGLE_MAPS_API_KEY,
        "capitales_json":  json.dumps(list(CAPITALES.keys())),
    }
    return render(request, "dijkstra_app/index.html", context)
 
 
# ─────────────────────────────────────────────
#  ENDPOINT: DIJKSTRA (ruta A → B)
# ─────────────────────────────────────────────
 
@csrf_exempt
def calcular(request):
    """
    POST /calcular/
    Body JSON: {"origen": "Lima", "destino": "Puno"}
    """
    if request.method != "POST":
        return JsonResponse({"error": "Método no permitido"}, status=405)
 
    try:
        data    = json.loads(request.body)
        origen  = data.get("origen", "").strip()
        destino = data.get("destino", "").strip()
 
        if not origen or not destino:
            return JsonResponse({"error": "Faltan origen o destino"}, status=400)
 
        if origen not in CAPITALES or destino not in CAPITALES:
            return JsonResponse({"error": "Ciudad no encontrada"}, status=404)
 
        distancia, camino = dijkstra(origen, destino)
 
        if distancia == float("inf") or not camino:
            return JsonResponse({"error": "No existe ruta entre esas ciudades"}, status=404)
 
        ruta_coords = [
            {
                "departamento": nombre,
                "capital":      CAPITALES[nombre].get("capital", nombre),
                "lat":          CAPITALES[nombre]["lat"],
                "lng":          CAPITALES[nombre]["lng"],
            }
            for nombre in camino
        ]
 
        return JsonResponse({
            "distancia_km": round(distancia, 2),
            "camino":       camino,
            "ruta_coords":  ruta_coords,
            "pasos":        len(camino) - 1,
        })
 
    except json.JSONDecodeError:
        return JsonResponse({"error": "JSON inválido"}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
 
 
# ─────────────────────────────────────────────
#  ENDPOINT: ALGORITMO GENÉTICO (TSP)
# ─────────────────────────────────────────────
 
@csrf_exempt
def tsp_genetico(request):
    """
    POST /tsp/
    Body JSON (todos opcionales):
    {
      "ciudades":         ["Lima","Cusco","Arequipa",...],  // None = todas
      "tamano_poblacion": 120,
      "num_generaciones": 600,
      "tasa_cruce":       0.85,
      "tasa_mutacion":    0.15
    }
 
    Response:
    {
      "mejor_ruta":      ["Lima","Arequipa",...],
      "distancia_total": 4821.5,
      "ruta_coords":     [{departamento, capital, lat, lng}, ...],
      "tramos":          [{de, a, distancia_km}, ...],
      "historial":       [float, ...],
      "tiempo_seg":      2.34,
      "generaciones":    600,
      "poblacion":       120
    }
    """
    if request.method != "POST":
        return JsonResponse({"error": "Método no permitido"}, status=405)
 
    try:
        data = json.loads(request.body) if request.body else {}
 
        ciudades_sel   = data.get("ciudades", None)        # None → todas
        tamano_pob     = int(data.get("tamano_poblacion", 120))
        num_gen        = int(data.get("num_generaciones", 600))
        tasa_cruce     = float(data.get("tasa_cruce", 0.85))
        tasa_mutacion  = float(data.get("tasa_mutacion", 0.15))
 
        # Validar ciudades si se enviaron
        if ciudades_sel:
            invalidas = [c for c in ciudades_sel if c not in CAPITALES]
            if invalidas:
                return JsonResponse(
                    {"error": f"Ciudades no encontradas: {invalidas}"}, status=404
                )
            if len(ciudades_sel) < 3:
                return JsonResponse(
                    {"error": "Se necesitan al menos 3 ciudades para el TSP"}, status=400
                )
 
        resultado = ejecutar_ag(
            capitales             = CAPITALES,
            ciudades_seleccionadas = ciudades_sel,
            tamano_poblacion      = tamano_pob,
            num_generaciones      = num_gen,
            tasa_cruce            = tasa_cruce,
            tasa_mutacion         = tasa_mutacion,
        )
 
        return JsonResponse(resultado)
 
    except json.JSONDecodeError:
        return JsonResponse({"error": "JSON inválido"}, status=400)
    except ValueError as e:
        return JsonResponse({"error": str(e)}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
 
 
# ─────────────────────────────────────────────
#  ENDPOINT: LISTAR CAPITALES
# ─────────────────────────────────────────────
 
def listar_capitales(request):
    """GET /capitales/ → JSON con todas las capitales."""
    datos = [
        {
            "departamento": nombre,
            "capital":      info.get("capital", nombre),
            "lat":          info["lat"],
            "lng":          info["lng"],
        }
        for nombre, info in CAPITALES.items()
    ]
    return JsonResponse({"capitales": datos})