from django.urls import path
from . import views
 
urlpatterns = [
    path("",           views.index,           name="index"),
    path("calcular/",  views.calcular,         name="calcular"),    # Dijkstra
    path("tsp/",       views.tsp_genetico,     name="tsp"),         # AG - TSP  ← NUEVO
    path("capitales/", views.listar_capitales, name="capitales"),   # JSON list
]
 