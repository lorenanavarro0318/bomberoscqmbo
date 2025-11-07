from django.contrib import admin
from django.db.models import Count
from .models import (
    Comuna, Compania, ClavesActos,
    InformeServicio, InformeRescate, InformeIncendio,
    VehiculoInvolucrado, Conductores, Lesionado, Afectado,
    MaterialPeligroso, Seguro, Concurrencia, RescateDet,
    Asistencia, OficialACargo, Estadistica, ConstanciaVoluntario,
    ConstanciaPolicial, TipoConstruccion, LugarInicio, VehiculoIncendio,
    DetalleDanos, TipoIncendio, IncendioDet
)

admin.site.register(InformeServicio)
admin.site.register(InformeIncendio)