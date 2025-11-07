from django.views.generic import TemplateView
from django.db.models import Count, Avg, F, ExpressionWrapper, DurationField, Q
from django.db.models.functions import TruncMonth
from core.erp.models import (
    InformeIncendio, InformeRescate, IncendioDet, RescateDet,
    InformeServicio, ClavesActos, Asistencia
)

from datetime import timedelta
import json

class DashboardView(TemplateView):
    template_name = 'vtc/body.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # === Totales generales ===
        cant_incendios = InformeIncendio.objects.count()
        cant_rescates = InformeRescate.objects.count()
        context['cant_incendios'] = cant_incendios
        context['cant_rescates'] = cant_rescates

        # === Conteo InformeServicio pendientes (informe_terminado=False) ===
        pendientes_is = InformeServicio.objects.filter(informe_terminado=False).count()
        context['pendientes_informe_servicio'] = pendientes_is

        # === KPI Detalle de Investigación (D.I.I.) ===
        # Solo contar DET con algún contenido real (no nulo / no solo espacios / algún booleano True)
        non_ws = r'\S'

        inc_dii_q = (
            Q(investigado_por__regex=non_ws) |
            Q(fecha__isnull=False) |
            Q(hora_inicio__isnull=False) |
            Q(hora_final__isnull=False) |
            Q(hora_llegada_primer_carro__isnull=False) |
            Q(a_cargo_de__regex=non_ws) |
            Q(nombre_oficial__regex=non_ws) |
            Q(causa__regex=non_ws) |
            Q(fotografias=True) | Q(muestras=True) | Q(videos=True) | Q(otros=True) |
            Q(especificar__regex=non_ws)
        )
        res_dii_q = (
            Q(investigado_por__regex=non_ws) |
            Q(fecha__isnull=False) |
            Q(hora_inicio__isnull=False) |
            Q(hora_final__isnull=False) |
            Q(hora_llegada_primer_carro__isnull=False) |
            Q(a_cargo_de__regex=non_ws) |
            Q(causa_vehiculo_1__regex=non_ws) |
            Q(causa_vehiculo_2__regex=non_ws) |
            Q(fotografias=True) | Q(muestras=True) | Q(videos=True) | Q(otros=True) |
            Q(especificar__regex=non_ws)
        )

        total_det_incendio = IncendioDet.objects.filter(inc_dii_q).count()
        total_det_rescate = RescateDet.objects.filter(res_dii_q).count()
        total_det_general = total_det_incendio + total_det_rescate

        total_informes = cant_incendios + cant_rescates
        porc_dii_general = round((total_det_general / total_informes) * 100, 1) if total_informes else 0
        porc_dii_incendio = round((total_det_incendio / cant_incendios) * 100, 1) if cant_incendios else 0
        porc_dii_rescate = round((total_det_rescate / cant_rescates) * 100, 1) if cant_rescates else 0

        context.update({
            'total_det_incendio': total_det_incendio,
            'total_det_rescate': total_det_rescate,
            'total_det_general': total_det_general,
            'porc_dii_general': porc_dii_general,
            'porc_dii_incendio': porc_dii_incendio,
            'porc_dii_rescate': porc_dii_rescate,
        })

        # === Promedio de duración entre hr610 y hr63 (Asistencia) ===
        dur_expr = ExpressionWrapper(F('hr610') - F('hr63'), output_field=DurationField())
        qs_dur = Asistencia.objects.filter(
            hr63__isnull=False, hr610__isnull=False, hr610__gte=F('hr63')
        )
        avg_dur = qs_dur.aggregate(avg=Avg(dur_expr))['avg']

        # formateo legible "Xh YYm"
        if avg_dur:
            total_min = int(avg_dur.total_seconds() // 60)
            horas, mins = divmod(total_min, 60)
            avg_legible = f"{horas}h {mins:02d}m"
        else:
            avg_legible = "0h 00m"

        context['avg_duracion_63_610'] = avg_legible
        context['cant_asistencias_con_duracion'] = qs_dur.count()

        # === Gráfico mensual ===
        incendios_por_mes = (
            InformeIncendio.objects
            .annotate(mes=TruncMonth('informe__fecha_creacion'))
            .values('mes')
            .annotate(total=Count('id'))
            .order_by('mes')
        )

        rescates_por_mes = (
            InformeRescate.objects
            .annotate(mes=TruncMonth('informe__fecha_creacion'))
            .values('mes')
            .annotate(total=Count('id'))
            .order_by('mes')
        )

        meses, incendios, rescates = [], [], []
        todos_los_meses = sorted(
            set([i['mes'] for i in incendios_por_mes if i['mes']] +
                [r['mes'] for r in rescates_por_mes if r['mes']])
        )
        for m in todos_los_meses:
            meses.append(m.strftime("%b %Y"))
            incendios.append(next((x['total'] for x in incendios_por_mes if x['mes'] == m), 0))
            rescates.append(next((x['total'] for x in rescates_por_mes if x['mes'] == m), 0))

        context['meses'] = json.dumps(meses)
        context['data_incendios'] = json.dumps(incendios)
        context['data_rescates'] = json.dumps(rescates)

        # === Gráfico de torta: distribución por Clave de Acto ===
        conteos_por_clave = (
            InformeServicio.objects
            .values('acto')
            .annotate(total=Count('id'))
            .order_by('-total')
        )

        ids_claves = [row['acto'] for row in conteos_por_clave if row['acto'] is not None]
        mapa_claves = ClavesActos.objects.in_bulk(ids_claves)

        TOP_N = 8
        labels, counts = [], []
        otros_total = 0

        for idx, row in enumerate(conteos_por_clave):
            acto_id = row['acto']
            total = row['total']
            if acto_id is None:
                nombre = "Sin Clave de Acto"
            else:
                obj = mapa_claves.get(acto_id)
                nombre = str(obj) if obj else f"Clave {acto_id}"

            if idx < TOP_N:
                labels.append(nombre)
                counts.append(total)
            else:
                otros_total += total

        if otros_total > 0:
            labels.append("Otros")
            counts.append(otros_total)

        context['acto_labels'] = json.dumps(labels, ensure_ascii=False)
        context['acto_counts'] = json.dumps(counts)

        return context
