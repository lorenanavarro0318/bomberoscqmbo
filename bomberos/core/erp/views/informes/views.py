from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from core.erp.mixins import ValidatePermissionRequiredMixin
from core.erp.models import InformeRescate, InformeIncendio, InformeServicio
from core.erp.forms import (
    InformeServicioForm, InformeRescateForm, InformeIncendioForm,
    VehiculoFormSet, ConductorFormSet, MaterialForm, MaterialFormSet, LesionadoFormSet,SeguroFormSet,
    RescateDetForm, AsistenciaFormSet, ConcurrenciaFormSet, OficialACargoForm, EstadisticaForm,
    ConstanciaVoluntario,ConstanciaVoluntarioFormSet,ConstanciaPolicialForm, TipoConstruccionForm, LugarInicioForm,
    VehiculoIncendioForm, VehiculoIncendioFormSet, DetalleDanosForm, TipoIncendioForm, AfectadoFormSet,
    IncendioDetForm, 
)
from django.views.generic import TemplateView
from django.utils import timezone
from django.views.decorators.http import require_GET
from django.urls import reverse

class InformeRescateCreateView(CreateView):
    model = InformeRescate
    template_name = "informes/rescate_create.html"
    form_class = InformeRescateForm
    success_url = reverse_lazy("erp:informes_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context["servicio_form"] = InformeServicioForm(self.request.POST)
            context["veh_formset"] = VehiculoFormSet(self.request.POST, instance=self.object)
            context["cond_formset"] = ConductorFormSet(self.request.POST, instance=self.object)
            context["mat_formset"] = MaterialFormSet(self.request.POST, instance=self.object)
            context["les_formset"] = LesionadoFormSet(self.request.POST, instance=self.object.informe if self.object else None)
            context["seg_formset"] = SeguroFormSet(self.request.POST, instance=self.object.informe if self.object else None)
            context["asis_formset"] = AsistenciaFormSet(self.request.POST, instance=self.object.informe if self.object else None)
            context["con_formset"] = ConcurrenciaFormSet(self.request.POST, instance=self.object.informe if self.object else None)
            context["det_form"] = RescateDetForm(self.request.POST)
            context["oficial_form"] = OficialACargoForm(self.request.POST)
            context["estadistica_form"] = EstadisticaForm(self.request.POST)
            context["vol_formset"] = ConstanciaVoluntarioFormSet(self.request.POST, instance=self.object.informe if self.object else None)
            context["cp_form"] = ConstanciaPolicialForm(self.request.POST)
        else:
            context["servicio_form"] = InformeServicioForm()
            context["veh_formset"] = VehiculoFormSet(instance=self.object)
            context["cond_formset"] = ConductorFormSet(instance=self.object)
            context["mat_formset"] = MaterialFormSet(instance=self.object)
            context["les_formset"] = LesionadoFormSet(instance=self.object.informe if self.object else None)
            context["seg_formset"] = SeguroFormSet(instance=self.object.informe if self.object else None)
            context["asis_formset"] = AsistenciaFormSet(instance=self.object.informe if self.object else None)
            context["con_formset"] = ConcurrenciaFormSet(instance=self.object.informe if self.object else None)
            context["det_form"] = RescateDetForm()
            context["oficial_form"] = OficialACargoForm()
            context["estadistica_form"] = EstadisticaForm()
            context["vol_formset"] = ConstanciaVoluntarioFormSet(instance=self.object.informe if self.object else None)
            context["cp_form"] = ConstanciaPolicialForm()
        return context

    def form_valid(self, form):
        context = self.get_context_data()

        # ðŸ”§ Clonamos POST para poder modificarlo
        post_data = self.request.POST.copy()

        # ðŸ•’ Si no se envÃ­a la fecha o estÃ¡ vacÃ­a, la completamos con la actual
        #if not post_data.get("fecha"):
            #post_data["fecha"] = timezone.now().strftime("%Y-%m-%dT%H:%M")
            #print(f"ðŸ•’ Fecha rellenada automÃ¡ticamente: {post_data['fecha']}")

        # Creamos un nuevo formulario con los datos corregidos
        servicio_form = InformeServicioForm(post_data)
        
        print("ðŸ§¾ POST completo:", dict(self.request.POST))
        print("ðŸ§¾ Fecha recibida:", self.request.POST.get("fecha_creacion"))

        print("ðŸ“… Fecha POST (tras correcciÃ³n):", post_data.get("fecha_creacion"))

        # ValidaciÃ³n independiente del formulario del servicio
        if not servicio_form.is_valid():
            print("âŒ Errores en servicio_form:", servicio_form.errors)
            return self.form_invalid(form)

        # Guardamos el servicio base
        servicio = servicio_form.save(commit=False)
        if not servicio.fecha_creacion:
            servicio.fecha_creacion = timezone.now()
        servicio.save()

        # Relacionar con el Informe de Rescate principal
        form.instance.informe = servicio
        self.object = form.save()

        # Guardar los demÃ¡s formsets y formularios secundarios
        veh_formset = context["veh_formset"]
        cond_formset = context["cond_formset"]
        mat_formset = context["mat_formset"]
        les_formset = context["les_formset"]
        seg_formset = context["seg_formset"]
        asis_formset = context["asis_formset"]
        con_formset = context["con_formset"]
        det_form = context["det_form"]
        oficial_form = context["oficial_form"]
        estadistica_form = context["estadistica_form"]
        vol_formset = context["vol_formset"]
        cp_form = context["cp_form"]

        # âœ… Guardado condicional con instancias correctas
        # Los que pertenecen a InformeRescate
        for fs in [veh_formset, cond_formset]:
            if fs.is_valid():
                fs.instance = self.object
                fs.save()

        # Los que pertenecen a InformeServicio
        for fs in [mat_formset, les_formset, seg_formset, asis_formset, con_formset, vol_formset]:
            if fs.is_valid():
                fs.instance = servicio
                fs.save()

        if det_form.is_valid():
            det = det_form.save(commit=False)
            det.informe = self.object
            det.save()

        if oficial_form.is_valid():
            oficial = oficial_form.save(commit=False)
            oficial.informe = servicio
            oficial.save()

        if estadistica_form.is_valid():
            estadistica = estadistica_form.save(commit=False)
            estadistica.informe = servicio
            estadistica.save()

        if cp_form.is_valid():
            cp = cp_form.save(commit=False)
            cp.informe = servicio
            cp.save()

        return redirect(self.success_url)







class InformeIncendioCreateView(CreateView):
    model = InformeIncendio
    template_name = "informes/incendio_create.html"
    form_class = InformeIncendioForm
    success_url = reverse_lazy("erp:informes_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context["servicio_form"] = InformeServicioForm(self.request.POST)
            context["tipocons_form"] = TipoConstruccionForm(self.request.POST)
            context["lugari_form"] = LugarInicioForm(self.request.POST)
            context["detdanos_form"] = DetalleDanosForm(self.request.POST)
            context["gas_form"] = GasIncendioForm(self.request.POST)
            context["tipoinc_form"] = TipoIncendioForm(self.request.POST)
            context["vehinc_formset"] = VehiculoIncendioFormSet(self.request.POST, instance=self.object)

            context["mat_formset"] = MaterialFormSet(self.request.POST, instance=self.object)
            context["les_formset"] = LesionadoFormSet(self.request.POST, instance=self.object.informe if self.object else None)
            context["afec_formset"] = AfectadoFormSet(self.request.POST, instance=self.object.informe if self.object else None)
            context["seg_formset"] = SeguroFormSet(self.request.POST, instance=self.object.informe if self.object else None)
            context["asis_formset"] = AsistenciaFormSet(self.request.POST, instance=self.object.informe if self.object else None)
            context["con_formset"] = ConcurrenciaFormSet(self.request.POST, instance=self.object.informe if self.object else None)
            context["deti_form"] = IncendioDetForm(self.request.POST)
            context["oficial_form"] = OficialACargoForm(self.request.POST)
            context["estadistica_form"] = EstadisticaForm(self.request.POST)

            # nuevos
            context["vol_formset"] = ConstanciaVoluntarioFormSet(self.request.POST, instance=self.object.informe if self.object else None)
            context["cp_form"] = ConstanciaPolicialForm(self.request.POST)

        else:
            context["servicio_form"] = InformeServicioForm()
            context["tipocons_form"] = TipoConstruccionForm()
            context["lugari_form"] = LugarInicioForm()
            context["detdanos_form"] = DetalleDanosForm()
            context["gas_form"] = GasIncendioForm()
            context["tipoinc_form"] = TipoIncendioForm()
            context["vehinc_formset"] = VehiculoIncendioFormSet(instance=self.object)

            context["mat_formset"] = MaterialFormSet(instance=self.object)
            context["les_formset"] = LesionadoFormSet(instance=self.object.informe if self.object else None)
            context["afec_formset"] = AfectadoFormSet(instance=self.object.informe if self.object else None)
            context["seg_formset"] = SeguroFormSet(instance=self.object.informe if self.object else None)
            context["asis_formset"] = AsistenciaFormSet(instance=self.object.informe if self.object else None)
            context["con_formset"] = ConcurrenciaFormSet(instance=self.object.informe if self.object else None)
            context["deti_form"] = IncendioDetForm()
            context["oficial_form"] = OficialACargoForm()
            context["estadistica_form"] = EstadisticaForm()

            context["vol_formset"] = ConstanciaVoluntarioFormSet(instance=self.object.informe if self.object else None)
            context["cp_form"] = ConstanciaPolicialForm()

        return context

    def form_valid(self, form):
        context = self.get_context_data()

        # ðŸ”§ Clonamos POST para poder modificarlo
        post_data = self.request.POST.copy()

        # ðŸ•’ Si no se envÃ­a la fecha o estÃ¡ vacÃ­a, la completamos con la actual
        if not post_data.get("fecha"):
            post_data["fecha"] = timezone.now().strftime("%Y-%m-%dT%H:%M")
            print(f"ðŸ•’ Fecha rellenada automÃ¡ticamente: {post_data['fecha']}")

        # Creamos un nuevo formulario de servicio con los datos corregidos
        servicio_form = InformeServicioForm(post_data)

        print("ðŸ“… Fecha POST (tras correcciÃ³n):", post_data.get("fecha"))

        # DemÃ¡s formularios y formsets
        tipocons_form = context["tipocons_form"]
        lugari_form = context["lugari_form"]
        tipoinc_form = context["tipoinc_form"]
        detdanos_form = context["detdanos_form"]
        gas_form = context["gas_form"]
        vehinc_formset = context["vehinc_formset"]
        mat_formset = context["mat_formset"]
        les_formset = context["les_formset"]
        afec_formset = context["afec_formset"]
        seg_formset = context["seg_formset"]
        asis_formset = context["asis_formset"]
        con_formset = context["con_formset"]
        deti_form = context["deti_form"]
        oficial_form = context["oficial_form"]
        estadistica_form = context["estadistica_form"]
        vol_formset = context["vol_formset"]
        cp_form = context["cp_form"]

        # ValidaciÃ³n del formulario base
        if not servicio_form.is_valid():
            print("âŒ Errores en servicio_form:", servicio_form.errors)
            return self.form_invalid(form)

        # Guardar informe base (InformeServicio)
        servicio = servicio_form.save(commit=False)
        if not servicio.fecha_creacion:
            servicio.fecha_creacion = timezone.now()
        servicio.save()

        # Relacionar con InformeIncendio
        form.instance.informe = servicio
        self.object = form.save()

        # âœ… Guardado con instancias correctas
        if vehinc_formset.is_valid():
            vehinc_formset.instance = self.object
            vehinc_formset.save()

        if afec_formset.is_valid():
            afec_formset.instance = self.object
            afec_formset.save()

        for fs in [mat_formset, les_formset, seg_formset, asis_formset, con_formset, vol_formset]:
            if fs.is_valid():
                fs.instance = servicio
                fs.save()

        # Guardar formularios individuales
        if deti_form.is_valid():
            deti = deti_form.save(commit=False)
            deti.informe = self.object
            deti.save()

        if tipocons_form.is_valid():
            tipocons = tipocons_form.save(commit=False)
            tipocons.informe = self.object
            tipocons.save()

        if lugari_form.is_valid():
            lugari = lugari_form.save(commit=False)
            lugari.informe = self.object
            lugari.save()

        if detdanos_form.is_valid():
            detdanos = detdanos_form.save(commit=False)
            detdanos.informe = self.object
            detdanos.save()
            
        if gas_form.is_valid():
            gas = gas_form.save(commit=False)
            gas.informe = self.object
            gas.save()

        if tipoinc_form.is_valid():
            tipoinc = tipoinc_form.save(commit=False)
            tipoinc.informe = self.object
            tipoinc.save()

        if oficial_form.is_valid():
            oficial = oficial_form.save(commit=False)
            oficial.informe = servicio
            oficial.save()

        if estadistica_form.is_valid():
            estadistica = estadistica_form.save(commit=False)
            estadistica.informe = servicio
            estadistica.save()

        if cp_form.is_valid():
            cp = cp_form.save(commit=False)
            cp.informe = servicio
            cp.save()

        return redirect(self.success_url)


        
        

class InformeListView(LoginRequiredMixin, ValidatePermissionRequiredMixin, ListView):
    model = InformeServicio
    template_name = 'informes/informe_list.html'
    permission_required = 'view_informe'

    @method_decorator(csrf_exempt)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        #Solo informes terminados
        return InformeServicio.objects.filter(informe_terminado=True)

    def post(self, request, *args, **kwargs):
        data = {}
        try:
            action = request.POST['action']
            if action == 'searchdata':
                data = []
                #TambiÃ©n filtra aquÃ­ para evitar mostrar no terminados
                for i in InformeServicio.objects.filter(informe_terminado=True):
                    data.append(i.toJSON())
            else:
                data['error'] = 'Ha ocurrido un error'
        except Exception as e:
            data['error'] = str(e)
        return JsonResponse(data, safe=False)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Informes terminados'
        context['create_url'] = reverse_lazy('erp:eleccioninformes')
        context['list_url'] = reverse_lazy('erp:informes_list')
        context['entity'] = 'Historial de Informes'
        return context
    


class InformeDeleteView(LoginRequiredMixin, ValidatePermissionRequiredMixin, DeleteView):
    model = InformeServicio
    template_name = 'informes/delete.html'
    success_url = reverse_lazy('erp:informesborrador_list')
    permission_required = 'delete_informe'
    url_redirect = success_url

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        self.object = self.get_object()
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        data = {}
        try:
            self.object.delete()
        except Exception as e:
            data['error'] = str(e)
        return JsonResponse(data)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'EliminaciÃ³n'
        context['entity'] = 'Informe'
        context['list_url'] = self.success_url
        return context


class InformeListBorradorView(LoginRequiredMixin, ValidatePermissionRequiredMixin, ListView):
    model = InformeServicio
    template_name = 'informes/informeborrador_list.html'
    permission_required = 'view_informeborrador'

    @method_decorator(csrf_exempt)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        #Solo informes terminados
        return InformeServicio.objects.filter(informe_terminado=False)

    def post(self, request, *args, **kwargs):
        data = {}
        try:
            action = request.POST['action']
            if action == 'searchdata':
                data = []
                #TambiÃ©n filtra aquÃ­ para evitar mostrar no terminados
                for i in InformeServicio.objects.filter(informe_terminado=False):
                    data.append(i.toJSON())
            else:
                data['error'] = 'Ha ocurrido un error'
        except Exception as e:
            data['error'] = str(e)
        return JsonResponse(data, safe=False)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Listado de Informes'
        context['create_url'] = reverse_lazy('erp:eleccioninformes')
        context['list_url'] = reverse_lazy('erp:informesborrador_list')
        context['entity'] = 'Informes en Borrador '
        return context



from django.utils import timezone
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import UpdateView
from core.erp.models import InformeRescate
from core.erp.forms import (
    InformeServicioForm, InformeRescateForm,
    VehiculoFormSet, ConductorFormSet, MaterialFormSet,
    LesionadoFormSet, SeguroFormSet, AsistenciaFormSet,
    ConcurrenciaFormSet, RescateDetForm, OficialACargoForm,
    EstadisticaForm, ConstanciaVoluntarioFormSet, ConstanciaPolicialForm
)


class InformeRescateUpdateView(UpdateView):
    model = InformeRescate
    template_name = "informes/rescate_create.html"
    form_class = InformeRescateForm
    success_url = reverse_lazy("erp:informes_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        rescate = self.object
        servicio = rescate.informe

        # Prefijos fijos para todos los formsets
        prefixes = {
            "veh": VehiculoFormSet,
            "cond": ConductorFormSet,
            "mat": MaterialFormSet,
            "les": LesionadoFormSet,
            "seg": SeguroFormSet,
            "asis": AsistenciaFormSet,
            "con": ConcurrenciaFormSet,
            "vol": ConstanciaVoluntarioFormSet,
        }

        if self.request.POST:
            context["servicio_form"] = InformeServicioForm(self.request.POST, instance=servicio)

            # Asignar correctamente instancias y prefijos
            context["veh_formset"] = VehiculoFormSet(self.request.POST, instance=rescate, prefix="veh")
            context["cond_formset"] = ConductorFormSet(self.request.POST, instance=rescate, prefix="cond")
            context["mat_formset"] = MaterialFormSet(self.request.POST, instance=servicio, prefix="mat")
            context["les_formset"] = LesionadoFormSet(self.request.POST, instance=servicio, prefix="les")
            context["seg_formset"] = SeguroFormSet(self.request.POST, instance=servicio, prefix="seg")
            context["asis_formset"] = AsistenciaFormSet(self.request.POST, instance=servicio, prefix="asis")
            context["con_formset"] = ConcurrenciaFormSet(self.request.POST, instance=servicio, prefix="con")
            context["vol_formset"] = ConstanciaVoluntarioFormSet(self.request.POST, instance=servicio, prefix="vol")

            # Formularios individuales
            context["det_form"] = RescateDetForm(self.request.POST, instance=getattr(rescate, "det", None))
            context["oficial_form"] = OficialACargoForm(self.request.POST, instance=getattr(servicio, "oficial_a_cargo", None))
            context["estadistica_form"] = EstadisticaForm(self.request.POST, instance=getattr(servicio, "estadistica", None))
            context["cp_form"] = ConstanciaPolicialForm(self.request.POST, instance=getattr(servicio, "constancia_policial", None))

        else:
            # Cargar instancias existentes
            context["servicio_form"] = InformeServicioForm(instance=servicio)

            context["veh_formset"] = VehiculoFormSet(instance=rescate, prefix="veh")
            context["cond_formset"] = ConductorFormSet(instance=rescate, prefix="cond")
            context["mat_formset"] = MaterialFormSet(instance=servicio, prefix="mat")
            context["les_formset"] = LesionadoFormSet(instance=servicio, prefix="les")
            context["seg_formset"] = SeguroFormSet(instance=servicio, prefix="seg")
            context["asis_formset"] = AsistenciaFormSet(instance=servicio, prefix="asis")
            context["con_formset"] = ConcurrenciaFormSet(instance=servicio, prefix="con")
            context["vol_formset"] = ConstanciaVoluntarioFormSet(instance=servicio, prefix="vol")

            context["det_form"] = RescateDetForm(instance=getattr(rescate, "det", None))
            context["oficial_form"] = OficialACargoForm(instance=getattr(servicio, "oficial_a_cargo", None))
            context["estadistica_form"] = EstadisticaForm(instance=getattr(servicio, "estadistica", None))
            context["cp_form"] = ConstanciaPolicialForm(instance=getattr(servicio, "constancia_policial", None))

        context["action"] = "edit"
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        post_data = self.request.POST.copy()
        servicio = self.object.informe

        servicio_form = InformeServicioForm(post_data, instance=servicio)

        # Formsets con prefijos coherentes
        veh_formset = context["veh_formset"]
        cond_formset = context["cond_formset"]
        mat_formset = context["mat_formset"]
        les_formset = context["les_formset"]
        seg_formset = context["seg_formset"]
        asis_formset = context["asis_formset"]
        con_formset = context["con_formset"]
        vol_formset = context["vol_formset"]

        det_form = context["det_form"]
        oficial_form = context["oficial_form"]
        estadistica_form = context["estadistica_form"]
        cp_form = context["cp_form"]

        # ValidaciÃ³n global
        valid = all([
            servicio_form.is_valid(),
            veh_formset.is_valid(), cond_formset.is_valid(),
            mat_formset.is_valid(), les_formset.is_valid(),
            seg_formset.is_valid(), asis_formset.is_valid(),
            con_formset.is_valid(), vol_formset.is_valid(),
            det_form.is_valid(), oficial_form.is_valid(),
            estadistica_form.is_valid(), cp_form.is_valid(),
        ])

        if not valid:
            print("âŒ Errores detectados en el UpdateView:")
            for name, frm in context.items():
                if hasattr(frm, "errors") and frm.errors:
                    print(f"ðŸ”¹ {name}: {frm.errors}")
            return self.form_invalid(form)

        # Guardar el servicio principal
        servicio = servicio_form.save(commit=False)
        servicio.save()

        # Guardar el informe principal (Rescate)
        form.instance.informe = servicio
        self.object = form.save()

        # Guardar formsets asociados al rescate
        for fs in [veh_formset, cond_formset]:
            fs.instance = self.object
            fs.save()

        # Guardar formsets asociados al servicio
        for fs in [mat_formset, les_formset, seg_formset, asis_formset, con_formset, vol_formset]:
            fs.instance = servicio
            fs.save()

        # Guardar formularios individuales
        det = det_form.save(commit=False)
        det.informe = self.object
        det.save()

        for subform in [oficial_form, estadistica_form, cp_form]:
            obj = subform.save(commit=False)
            obj.informe = servicio
            obj.save()

        return redirect(self.success_url)




from django.utils import timezone
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import UpdateView

from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import UpdateView
from django.utils import timezone

from core.erp.models import InformeIncendio
from core.erp.forms import (
    InformeServicioForm, InformeIncendioForm, TipoConstruccionForm,
    LugarInicioForm, DetalleDanosForm, GasIncendioForm, TipoIncendioForm,
    VehiculoIncendioFormSet, MaterialFormSet, LesionadoFormSet, AfectadoFormSet,
    SeguroFormSet, AsistenciaFormSet, ConcurrenciaFormSet, IncendioDetForm,
    OficialACargoForm, EstadisticaForm, ConstanciaVoluntarioFormSet,
    ConstanciaPolicialForm
)


class InformeIncendioUpdateView(UpdateView):
    model = InformeIncendio
    template_name = "informes/incendio_create.html"
    form_class = InformeIncendioForm
    success_url = reverse_lazy("erp:informes_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        incendio = self.object
        servicio = incendio.informe

        if self.request.POST:
            context["servicio_form"] = InformeServicioForm(self.request.POST, instance=servicio)
            context["tipocons_form"] = TipoConstruccionForm(self.request.POST, instance=getattr(incendio, "tipoconstruccion", None))
            context["lugari_form"] = LugarInicioForm(self.request.POST, instance=getattr(incendio, "lugarinicio", None))
            context["detdanos_form"] = DetalleDanosForm(self.request.POST, instance=getattr(incendio, "detalledanos", None))
            context["gas_form"] = GasIncendioForm(self.request.POST, instance=getattr(incendio, "gasincendio", None))
            context["tipoinc_form"] = TipoIncendioForm(self.request.POST, instance=getattr(incendio, "tipoincendio", None))
            context["vehinc_formset"] = VehiculoIncendioFormSet(self.request.POST, instance=incendio)

            context["mat_formset"] = MaterialFormSet(self.request.POST, instance=servicio)
            context["les_formset"] = LesionadoFormSet(self.request.POST, instance=servicio)
            context["afec_formset"] = AfectadoFormSet(self.request.POST, instance=incendio)
            context["seg_formset"] = SeguroFormSet(self.request.POST, instance=servicio)
            context["asis_formset"] = AsistenciaFormSet(self.request.POST, instance=servicio)
            context["con_formset"] = ConcurrenciaFormSet(self.request.POST, instance=servicio)
            context["deti_form"] = IncendioDetForm(self.request.POST, instance=getattr(incendio, "deti", None))
            context["oficial_form"] = OficialACargoForm(self.request.POST, instance=getattr(servicio, "oficial_a_cargo", None))
            context["estadistica_form"] = EstadisticaForm(self.request.POST, instance=getattr(servicio, "estadistica", None))
            context["vol_formset"] = ConstanciaVoluntarioFormSet(self.request.POST, instance=servicio)
            context["cp_form"] = ConstanciaPolicialForm(self.request.POST, instance=getattr(servicio, "constancia_policial", None))

        else:
            context["servicio_form"] = InformeServicioForm(instance=servicio)
            context["tipocons_form"] = TipoConstruccionForm(instance=getattr(incendio, "tipoconstruccion", None))
            context["lugari_form"] = LugarInicioForm(instance=getattr(incendio, "lugarinicio", None))
            context["detdanos_form"] = DetalleDanosForm(instance=getattr(incendio, "detalledanos", None))
            context["gas_form"] = GasIncendioForm(instance=getattr(incendio, "gasincendio", None))
            context["tipoinc_form"] = TipoIncendioForm(instance=getattr(incendio, "tipoincendio", None))
            context["vehinc_formset"] = VehiculoIncendioFormSet(instance=incendio)

            context["mat_formset"] = MaterialFormSet(instance=servicio)
            context["les_formset"] = LesionadoFormSet(instance=servicio)
            context["afec_formset"] = AfectadoFormSet(instance=incendio)
            context["seg_formset"] = SeguroFormSet(instance=servicio)
            context["asis_formset"] = AsistenciaFormSet(instance=servicio)
            context["con_formset"] = ConcurrenciaFormSet(instance=servicio)
            context["deti_form"] = IncendioDetForm(instance=getattr(incendio, "deti", None))
            context["oficial_form"] = OficialACargoForm(instance=getattr(servicio, "oficial_a_cargo", None))
            context["estadistica_form"] = EstadisticaForm(instance=getattr(servicio, "estadistica", None))
            context["vol_formset"] = ConstanciaVoluntarioFormSet(instance=servicio)
            context["cp_form"] = ConstanciaPolicialForm(instance=getattr(servicio, "constancia_policial", None))

        context["action"] = "edit"
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        post_data = self.request.POST.copy()
        servicio = self.object.informe

        # Formularios principales
        servicio_form = InformeServicioForm(post_data, instance=servicio)
        tipocons_form = context["tipocons_form"]
        lugari_form = context["lugari_form"]
        detdanos_form = context["detdanos_form"]
        gas_form = context["gas_form"]
        tipoinc_form = context["tipoinc_form"]
        deti_form = context["deti_form"]
        oficial_form = context["oficial_form"]
        estadistica_form = context["estadistica_form"]
        cp_form = context["cp_form"]

        # Formsets
        vehinc_formset = context["vehinc_formset"]
        mat_formset = context["mat_formset"]
        les_formset = context["les_formset"]
        afec_formset = context["afec_formset"]
        seg_formset = context["seg_formset"]
        asis_formset = context["asis_formset"]
        con_formset = context["con_formset"]
        vol_formset = context["vol_formset"]

        valid = all([
            servicio_form.is_valid(),
            tipocons_form.is_valid(),
            lugari_form.is_valid(),
            detdanos_form.is_valid(),
            gas_form.is_valid(),
            tipoinc_form.is_valid(),
            deti_form.is_valid(),
            oficial_form.is_valid(),
            estadistica_form.is_valid(),
            cp_form.is_valid(),
            vehinc_formset.is_valid(),
            mat_formset.is_valid(),
            les_formset.is_valid(),
            afec_formset.is_valid(),
            seg_formset.is_valid(),
            asis_formset.is_valid(),
            con_formset.is_valid(),
            vol_formset.is_valid(),
        ])

        if not valid:
            print("âŒ Errores detectados en el UpdateView (Incendio):")
            for name, frm in context.items():
                if hasattr(frm, "errors") and frm.errors:
                    print(f"ðŸ”¹ {name}: {frm.errors}")
            return self.form_invalid(form)

        # âœ… Guardar InformeServicio
        servicio = servicio_form.save(commit=False)
        servicio.save()

        # âœ… Guardar principal InformeIncendio
        form.instance.informe = servicio
        self.object = form.save()

        # âœ… Guardar formsets vinculados al incendio
        for fs in [vehinc_formset, afec_formset]:
            fs.instance = self.object
            fs.save()

        # âœ… Guardar formsets vinculados al servicio
        for fs in [mat_formset, les_formset, seg_formset, asis_formset, con_formset, vol_formset]:
            fs.instance = servicio
            fs.save()

        # âœ… Guardar subformularios dependientes del incendio (evita duplicaciÃ³n OneToOne)
        for subform in [tipocons_form, lugari_form, detdanos_form, gas_form, tipoinc_form, deti_form]:
            if subform.is_valid():
                obj = subform.save(commit=False)
                obj.informe = self.object
                existing = type(obj).objects.filter(informe=self.object).first()
                if existing:
                    subform.instance = existing
                subform.save()

        # âœ… Guardar subformularios dependientes del servicio
        for subform in [oficial_form, estadistica_form, cp_form]:
            if subform.is_valid():
                obj = subform.save(commit=False)
                obj.informe = servicio
                existing = type(obj).objects.filter(informe=servicio).first()
                if existing:
                    subform.instance = existing
                subform.save()

        return redirect(self.success_url)





# ---------- PDF RESCATE (look del Informe de Servicio) ----------
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from django.contrib.staticfiles import finders
from xml.sax.saxutils import escape
import os, re

from core.erp.models import InformeRescate, InformeIncendio

def informe_rescate_pdf(request, pk):
    rescate = get_object_or_404(InformeRescate, pk=pk)
    servicio = rescate.informe

    # -------------------- HTTP + DOC --------------------
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="informe_rescate_{rescate.pk}.pdf"'

    doc = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=30, leftMargin=30,
        topMargin=30, bottomMargin=30
    )

    # -------------------- STYLES --------------------
    styles = getSampleStyleSheet()
    # títulos
    if "H2Center" not in styles:
        styles.add(ParagraphStyle(name="H2Center", parent=styles["Heading2"], alignment=TA_CENTER))
    if "TitleBig" not in styles:
        styles.add(ParagraphStyle(name="TitleBig", parent=styles["Normal"],
                                  fontName="Helvetica-Bold", fontSize=18, leading=22, alignment=TA_CENTER))
    if "OrgSmall" not in styles:
        styles.add(ParagraphStyle(name="OrgSmall", parent=styles["Normal"],
                                  fontName="Helvetica", fontSize=8, leading=12, alignment=TA_CENTER))
    # celdas
    if "LabelCell" not in styles:
        styles.add(ParagraphStyle(name="LabelCell", parent=styles["Normal"],
                                  fontName="Helvetica", fontSize=9, leading=11, alignment=TA_LEFT))
    if "BodyCell" not in styles:
        styles.add(ParagraphStyle(name="BodyCell", parent=styles["Normal"],
                                  fontName="Helvetica", fontSize=9, leading=11, alignment=TA_LEFT, wordWrap='LTR'))
    if "NumCell" not in styles:
        styles.add(ParagraphStyle(name="NumCell", parent=styles["BodyCell"], alignment=TA_CENTER))

    def soft_wrap_tokens(s: str, width: int = 18) -> str:
        # inserta zero-width space para que ReportLab pueda cortar palabras largas (patentes, RUN, etc.)
        def _split(tok):
            return re.sub(rf'(\S{{{width}}})(?=\S)', r'\1&#8203;', tok) if len(tok) > width else tok
        return " ".join(_split(t) for t in str(s).split(" "))

    def L(text):  # etiqueta gris
        return Paragraph(escape(str(text) if text is not None else ""), styles["LabelCell"])

    def C(val):   # contenido con wrap
        if val is None:
            val = ""
        txt = soft_wrap_tokens(escape(str(val)))
        return Paragraph(txt, styles["BodyCell"])

    def N(val):   # numérica/centrada
        if val in (None, ""):
            return Paragraph("", styles["NumCell"])
        return Paragraph(escape(str(val)), styles["NumCell"])

    def check(v): return "?" if bool(v) else "?"

    def fmt_time(t): return t.strftime("%H:%M") if t else ""
    def fmt_date(d): return d.strftime("%d-%m-%Y") if d else ""

    # -------------------- ENCABEZADO CON LOGOS --------------------
    def _find_static(path):
        p = finders.find(path)
        return p or os.path.join(os.getcwd(), "static", path)

    def make_logo(path, max_w, max_h, align="LEFT"):
        if not (path and os.path.exists(path)):
            return Spacer(max_w, max_h)
        iw, ih = ImageReader(path).getSize()
        scale = min(max_w / iw, max_h / ih)
        img = Image(path, width=iw * scale, height=ih * scale)
        img.hAlign = align
        return img

    LOGO_W, LOGO_H = 58 * mm, 28 * mm
    left_logo_path  = _find_static("img/logo bomberos chile.PNG")
    right_logo_path = _find_static("img/LOGO.PNG")

    left_logo  = make_logo(left_logo_path,  LOGO_W, LOGO_H, "LEFT")
    right_logo = make_logo(right_logo_path, LOGO_W, LOGO_H, "RIGHT")

    org1  = Paragraph("CUERPO DE BOMBEROS DE COQUIMBO", styles["OrgSmall"])
    org2  = Paragraph("COMANDANCIA", styles["OrgSmall"])
    title = Paragraph("<u>INFORME DE SERVICIO RESCATE</u>", styles["TitleBig"])

    center_block = Table(
        [[org1], [org2], [Spacer(1, 8)], [title]],
        colWidths=[doc.width - (LOGO_W * 2)]
    )
    center_block.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING",   (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 0),
    ]))

    header = Table(
        [[left_logo, center_block, right_logo]],
        colWidths=[LOGO_W, doc.width - (LOGO_W * 2), LOGO_W]
    )
    header.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN",  (0, 0), (0, 0), "LEFT"),
        ("ALIGN",  (2, 0), (2, 0), "RIGHT"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING",   (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 6),
    ]))

    elements = []
    elements.append(header)
    elements.append(Spacer(1, 6))

    # -------------------- DATOS GENERALES --------------------
    acto_text = ""
    if servicio.acto:
        clave = getattr(servicio.acto, "clave", "")
        significado = getattr(servicio.acto, "significado", "")
        acto_text = f"{clave} — {significado}".strip(" —")

    data_generales = [
        [L("Acto"),        C(acto_text)],
        [L("Correlativo"), C(servicio.correlativo)],
        [L("Fecha"),       C(servicio.fecha_creacion.strftime("%d-%m-%Y %H:%M") if servicio.fecha_creacion else "")],
        [L("Dirección"),   C(servicio.direccion)],
        [L("Número"),      C(servicio.numero)],
        [L("Esquina"),     C(servicio.esquina)],
        [L("Población"),   C(servicio.poblacion)],
        [L("Block Nº"),    C(servicio.block)],
        [L("Dpto"),        C(servicio.depto)],
        [L("Comuna"),      C(servicio.comuna)],
        [L("Sector"),      C(servicio.sector)],
    ]
    t_generales = Table(data_generales, colWidths=[120, 400])
    t_generales.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))

    elements.append(Paragraph("<b>Datos Generales</b>", styles["Heading2"]))
    elements.append(t_generales)
    elements.append(Spacer(1, 12))

    # -------------------- CARACTERÍSTICAS DEL LUGAR --------------------
    elements.append(Paragraph("<b>Características del Lugar</b>", styles["Heading2"]))
    lugar_data = [
        [f"{check(servicio.lugar_casa)} Casa", f"{check(servicio.lugar_depart)} Departamento"],
        [f"{check(servicio.lugar_negocio)} Negocio", f"{check(servicio.lugar_edifpubl)} Edificio Público"],
        [f"{check(servicio.lugar_industria)} Industria", f"{check(servicio.lugar_sitio_eriazo)} Sitio Eriazo"],
        [f"{check(servicio.lugar_est_educac)} Establecimiento Educacional", f"{check(servicio.lugar_via_publica)} Vía Pública"],
        [f"Otros: {servicio.lugar_otros or ''}", ""],
    ]
    t_lugar = Table(lugar_data, colWidths=[260, 260])
    t_lugar.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    elements.append(t_lugar)
    elements.append(Spacer(1, 12))

    # -------------------- DATOS ESPECÍFICOS RESCATE --------------------
    elements.append(Paragraph("<b>Datos Vehículos Afectados</b>", styles["Heading2"]))

    # Vehículos
    vehiculos = rescate.vehiculos.all()
    elements.append(Paragraph(f"Cantidad de Vehículos: <b>{vehiculos.count()}</b>", styles["Normal"]))
    if vehiculos.exists():
        v_rows = [[L("Placa Patente"), L("Marca"), L("Modelo"), L("Ocupantes"), L("Daño"), L("Inc. Origen")]]
        for v in vehiculos:
            v_rows.append([C(v.placa_patente), C(v.marca), C(v.modelo),
                           N(v.cantidad_ocupantes), C(v.dano), C(v.inc_origen)])
        t_veh = Table(v_rows, colWidths=[90, 90, 90, 90, 80, 80], repeatRows=1, splitByRow=1)
        t_veh.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        elements.append(t_veh)
    elements.append(Spacer(1, 12))

    # Conductores
    elements.append(Paragraph("<b>Datos Conductores Afectados</b>", styles["Heading2"]))
    conductores = rescate.conductores.all()
    if conductores.exists():
        c_rows = [[L("Nombre"), L("RUT")]]
        for c in conductores:
            c_rows.append([C(c.nombre), C(c.rut)])
        t_cond = Table(c_rows, colWidths=[260, 260], repeatRows=1, splitByRow=1)
        t_cond.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ]))
        elements.append(t_cond)
    elements.append(Spacer(1, 12))

    # Materiales Peligrosos
    elements.append(Paragraph("<b> Materiales Peligrosos</b>", styles["Heading2"]))
    materiales = servicio.materiales.all()
    if materiales.exists():
        m_rows = [[L("Tipo"), L("Nombre"), L("Compañía"), L("Cantidad")]]
        for m in materiales:
            m_rows.append([C(m.get_tipo_display() or ""), C(m.nombre), C(m.compania_distribuidora), C(m.cantidad)])
        t_mat = Table(m_rows, colWidths=[150, 150,150,70], repeatRows=1, splitByRow=1)
        t_mat.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ]))
        elements.append(t_mat)
    elements.append(Spacer(1, 12))

    # Lesionados (tránsito)
    elements.append(Paragraph("<b>Datos Personas Lesionadas</b>", styles["Heading2"]))
    lesionados = servicio.lesionados.all()
    if lesionados.exists():
        l_rows = [[L("Nombre"), L("RUN"), L("Sexo"), L("Edad"), L("Vehículo"), L("Fallecido")]]
        for l in lesionados:
            l_rows.append([C(l.nombre), C(l.run), C(l.sexo), N(l.edad), C(l.vehiculo), C("Sí" if l.fallecido else "No")])
        t_les = Table(l_rows, colWidths=[170, 85, 50, 40, 80], repeatRows=1, splitByRow=1)
        t_les.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ]))
        elements.append(t_les)
    elements.append(Spacer(1, 12))

    # Seguros
    elements.append(Paragraph("<b>Seguros</b>", styles["Heading2"]))
    seguros = servicio.seguros.all()
    if seguros.exists():
        s_rows = [[L("Compañía"), L("Especies Aseguradas")]]
        for s in seguros:
            s_rows.append([C(s.compania), C(s.especies_aseguradas)])
        t_seg = Table(s_rows, colWidths=[260, 260], repeatRows=1, splitByRow=1)
        t_seg.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ]))
        elements.append(t_seg)
        elements.append(Spacer(1, 12))

    # -------------------- USO EXCLUSIVO DEL DET (D.I.I.) --------------------
    
    det = getattr(rescate, "det", None)
    def SINO(flag):  # Sí/No
        return "Sí" if bool(flag) else "No"

    elements.append(Paragraph("<b>USO EXCLUSIVO DEL DET (D.I.I.)</b>", styles["Heading2"]))
    if det:
        det_1 = [
            [L("Investigado Por"), C(det.investigado_por)],
            [L("Fecha"),           C(fmt_date(det.fecha))],
            [L("Hora LLegada Primer Carro"), C(fmt_time(det.hora_llegada_primer_carro))],
            [L("Hora Inicio"),     C(fmt_time(det.hora_inicio))],
            [L("Hora Final"),      C(fmt_time(det.hora_final))],
            [L("A Cargo De"),      C(det.a_cargo_de)],
            [L("Causa Vehículo N°1"), C(det.causa_vehiculo_1)],
            [L("Causa Vehículo N°2"), C(det.causa_vehiculo_2)],
            [L("Evidencia con Fotografías"), C(SINO(det.fotografias))],
            [L("Evidencia con Muestras"), C(SINO(det.muestras))],
            [L("Evidencia con Video (s)"), C(SINO(det.videos))],
            [L("Otras Evidencias"), C(SINO(det.otros))],
            [L("Especificar"), C(det.especificar)],


        ]
        t_det1 = Table(det_1, colWidths=[170, 350], splitByRow=1)
        t_det1.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(t_det1)
        elements.append(Spacer(1, 6))

    # Asistencias
    elements.append(Paragraph("<b>Asistencias</b>", styles["Heading2"]))
    asistencias = servicio.asistencias.all()
    if asistencias.exists():
        a_rows = [[L("Compañía"), L("Unidad"), L("Hr. 6-3"), L("Hr. 6-9"), L("Hr. 6-10")]]
        for a in asistencias:
            a_rows.append([
                C(a.compania), C(a.unidad),
                C(a.hr63.strftime("%d-%m-%Y %H:%M") if a.hr63 else ""),
                C(a.hr69.strftime("%d-%m-%Y %H:%M") if a.hr69 else ""),
                C(a.hr610.strftime("%d-%m-%Y %H:%M") if a.hr610 else ""),
            ])
        t_as = Table(a_rows, colWidths=[120, 100, 100, 100], repeatRows=1, splitByRow=1)
        t_as.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ]))
        elements.append(t_as)
    elements.append(Spacer(1, 12))

    # -------------------- CONCURRENCIA --------------------
    elements.append(Paragraph("<b>Concurrieron</b>", styles["Heading2"]))
    concurrencias = servicio.concurrencias.all()
    if concurrencias.exists():
        con_rows = [[L("Tipo"), L("Procedencia"), L("Nº Móviles"), L("A Cargo")]]
        for c in concurrencias:
            con_rows.append([C(c.get_tipo_display() or ""), C(c.procedencia), N(c.num_moviles), C(c.a_cargo)])
        t_con = Table(con_rows, colWidths=[130, 130, 130, 130], repeatRows=1, splitByRow=1)
        t_con.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ]))
        elements.append(t_con)
        elements.append(Spacer(1, 12))

    # -------------------- RESPONSABLES --------------------
    elements.append(Paragraph("<b>Responsables</b>", styles["Heading2"]))
    of = getattr(servicio, "oficial_a_cargo", None)
    es = getattr(servicio, "estadistica", None)
    data_resp = [
        [L("Oficial a Cargo"), C(getattr(of, "nombre", "") or ""),
         L("Grado"),           C(getattr(of, "grado", "") or ""),
         L("Compañía"),        C(getattr(of, "compania", "") or "")],
        [L("Tomo Estadísticas"), C(getattr(es, "nombre", "") or ""),
         L("Grado"),             C(getattr(es, "grado", "") or ""),
         L("Compañía"),          C(getattr(es, "compania", "") or "")],
    ]
    t_resp = Table(data_resp, colWidths=[100, 150, 40, 100, 60,70], splitByRow=1)
    t_resp.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("BACKGROUND", (2, 0), (2, -1), colors.lightgrey),
        ("BACKGROUND", (4, 0), (4, -1), colors.lightgrey),
    ]))
    elements.append(t_resp)
    elements.append(Spacer(1, 12))



    # -------------------- VOLUNTARIOS LESIONADOS (CONSTANCIA) --------------------
    # Intentamos obtener el queryset desde distintas relaciones/nombres
    try:
        vol_qs = servicio.voluntarios.all()
    except AttributeError:
        try:
            vol_qs = servicio.constanciavoluntario_set.all()
        except AttributeError:
            try:
                # import local por si el modelo no está importado arriba
                from core.erp.models import ConstanciaVoluntario as _ConstVol
            except Exception:
                _ConstVol = None
            vol_qs = _ConstVol.objects.filter(informe=servicio) if _ConstVol else []

    # Render si hay registros
    try:
        has_vol = vol_qs.exists()
    except AttributeError:
        has_vol = bool(vol_qs)

    if has_vol:
        elements.append(Paragraph("<b>Constancia de Voluntario(s) Lesionado(s)</b>", styles["Heading2"]))

        vol_data = [["Nombre", "Compañía", "Nº Registro"]]
        for v in vol_qs:
            vol_data.append([
                getattr(v, "nombre", "") or "",
                getattr(v, "compania", "") or "",
                getattr(v, "numero_registro", "") or "",
            ])

        # 200 + 200 + 120 ˜ ancho usado en Incendio (se ve armónico con doc.width)
        vol_table = Table(vol_data, colWidths=[200, 200, 120], repeatRows=1)
        vol_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID",       (0, 0), (-1, -1), 0.5, colors.black),
            ("VALIGN",     (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING",(0, 0), (-1, -1), 4),
            ("RIGHTPADDING",(0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 2),
        ]))

        elements.append(vol_table)
        elements.append(Spacer(1, 12))




    # -------------------- CONSTANCIA POLICIAL / ADMINISTRATIVA --------------------
    const = getattr(servicio, "constancia_policial", None)
    elements.append(Paragraph("<b>Constancia Policial</b>", styles["Heading2"]))
    const_data = [
        [L("Comisaría"),    C(getattr(const, "comisaria", "") or "")],
        [L("Libro Nº"),     C(getattr(const, "libro_numero", "") or "")],
        [L("Hoja Nº"),      C(getattr(const, "hoja_numero", "") or "")],
        [L("Párrafo"),      C(getattr(const, "parrafo", "") or "")],
        [L("Constancia dejada por"), C(getattr(const, "constancia_dejada_por", "") or "")],
        [L("Cargo"),        C(getattr(const, "cargo", "") or "")],
        [L("Fecha"),        C(fmt_date(getattr(const, "fecha", None)))],
    ]
    t_const = Table(const_data, colWidths=[120, 400], splitByRow=1)
    t_const.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_const)
    elements.append(Spacer(1, 36))


    # -------------------- RESUMEN DEL ACTO --------------------
    elements.append(Paragraph("<b>Resumen del Acto</b>", styles["Heading2"]))
    elements.append(Paragraph(escape(servicio.resumen or ""), styles["Normal"]))
    elements.append(Spacer(1, 100))

    # -------------------- FIRMA --------------------
    from reportlab.platypus.flowables import HRFlowable
    firma_style = ParagraphStyle("FirmaCaption", parent=styles["Normal"], alignment=TA_CENTER, fontName="Helvetica", fontSize=10)
    elements.append(HRFlowable(width="60%", thickness=1, color=colors.black, hAlign="CENTER", spaceBefore=0, spaceAfter=2))
    elements.append(Paragraph("FIRMA OFICIAL", firma_style))
    elements.append(Spacer(1, 12))

    # -------------------- BUILD --------------------
    doc.build(elements)
    return response


# ---------- PDF INCENDIO COMPLETO Y CORREGIDO ----------
def informe_incendio_pdf(request, pk):
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib import colors
    from core.erp.models import (
        TipoConstruccion, LugarInicio, DetalleDanos, TipoIncendio,
        VehiculoIncendio, Afectado, Lesionado, MaterialPeligroso,
        Concurrencia, Seguro
    )

    incendio = get_object_or_404(InformeIncendio, pk=pk)
    servicio = incendio.informe

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="informe_incendio_{incendio.pk}.pdf"'

    doc = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=30, leftMargin=30,
        topMargin=30, bottomMargin=30
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="H2Center", parent=styles["Heading2"], alignment=TA_CENTER))
    from xml.sax.saxutils import escape
    import re

    styles.add(ParagraphStyle(
        name="LabelCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=11,
    ))
    styles.add(ParagraphStyle(
        name="BodyCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=11,
        wordWrap='LTR',
    ))

    def soft_wrap_tokens(s: str, width: int = 18) -> str:
        def _split(tok):
            return re.sub(rf'(\S{{{width}}})(?=\S)', r'\1&#8203;', tok) if len(tok) > width else tok
        return " ".join(_split(t) for t in s.split(" "))

    def label(text):
        return Paragraph(escape(text), styles["LabelCell"])

    def cell(val):
        if not val:
            return Paragraph("", styles["BodyCell"])
        txt = escape(str(val))
        txt = soft_wrap_tokens(txt)
        return Paragraph(txt, styles["BodyCell"])
    # === HASTA AQUÍ ===

    
    elements = []

    def check(v): return "?" if bool(v) else "?"

    # ===== ENCABEZADO: logos + bloque centrado con espaciado y logos proporcionales =====
    from reportlab.platypus import Image, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.lib.utils import ImageReader
    from django.contrib.staticfiles import finders
    import os

    # estilos
    styles.add(ParagraphStyle(
        name="OrgSmall",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=12,
        alignment=1,   # centrado
    ))
    styles.add(ParagraphStyle(
        name="TitleBig",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        alignment=1,   # centrado
    ))

    def _find_static(path):
        p = finders.find(path)
        return p or os.path.join(settings.BASE_DIR, "static", path)

    # --- función para crear logos manteniendo proporción (sin deformar)
    def make_logo(path, max_w, max_h):
        if not (path and os.path.exists(path)):
            return Spacer(max_w, max_h)
        iw, ih = ImageReader(path).getSize()
        scale = min(max_w / iw, max_h / ih)  # respeta aspect ratio
        img = Image(path, width=iw * scale, height=ih * scale)
        img.hAlign = "RIGHT"
        return img

    # rutas (si tienes dos logos distintos, cambia el de la derecha)
    left_logo_path  = _find_static("img/logo bomberos chile.PNG")
    right_logo_path = _find_static("img/LOGO.PNG")  # p.ej. "img/LOGO_DER.PNG" si es otro

    # tamaños máximos
    LOGO_W = 58 * mm
    LOGO_H = 28 * mm

    left_logo  = make_logo(left_logo_path,  LOGO_W, LOGO_H)
    right_logo = make_logo(right_logo_path, LOGO_W, LOGO_H)

    # bloque de texto centrado (con más espacio entre COMANDANCIA y el título)
    org1  = Paragraph("CUERPO DE BOMBEROS DE COQUIMBO", styles["OrgSmall"])
    org2  = Paragraph("COMANDANCIA", styles["OrgSmall"])
    title = Paragraph("<u>INFORME DE SERVICIO</u>", styles["TitleBig"])

    center_block = Table(
        [[org1],
        [org2],
        [Spacer(1, 8)],      # <-- mayor separación entre COMANDANCIA y el título
        [title]],
        colWidths=[doc.width - (LOGO_W * 2)]
    )
    center_block.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING",   (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 0),
    ]))

    # fila del encabezado
    header = Table(
        [[left_logo, center_block, right_logo]],
        colWidths=[LOGO_W, doc.width - (LOGO_W * 2), LOGO_W]
    )
    header.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN",  (0, 0), (0, 0), "LEFT"),
        ("ALIGN",  (2, 0), (2, 0), "RIGHT"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING",   (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 6),
    ]))

    elements.append(header)
    elements.append(Spacer(1, 6))
    # ===== fin encabezado =====


    # -------------------- DATOS GENERALES --------------------
    acto_text = ""
    if servicio.acto:
        clave = getattr(servicio.acto, "clave", "")
        significado = getattr(servicio.acto, "significado", "")
        acto_text = f"{clave} — {significado}".strip(" —")

    data_generales = [
        [label("Acto"),        cell(acto_text)],
        [label("Correlativo"), cell(servicio.correlativo)],
        [label("Fecha"),       cell(servicio.fecha_creacion.strftime("%d-%m-%Y %H:%M") if servicio.fecha_creacion else "")],
        [label("Dirección"),   cell(servicio.direccion)],
        [label("Número"),      cell(servicio.numero)],
        [label("Esquina"),     cell(servicio.esquina)],
        [label("Población"),   cell(servicio.poblacion)],
        [label("Block Nº"),    cell(servicio.block)],
        [label("Dpto"),        cell(servicio.depto)],
        [label("Comuna"),      cell(servicio.comuna)],
        [label("Sector"),      cell(servicio.sector)],
    ]

    table_generales = Table(data_generales, colWidths=[120, 400])
    table_generales.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))

    elements.append(Paragraph("<b>Datos Generales</b>", styles["Heading2"]))
    elements.append(table_generales)
    elements.append(Spacer(1, 12))


    # -------------------- GRUPO FAMILIAR --------------------
    elements.append(Paragraph("<b>Grupo Familiar</b>", styles["Heading2"]))
    gf_data = [
        ["Ocupado por", incendio.nombre_ocupante or ""],
        ["Cédula Identidad", incendio.cedula_identidad or ""],
        ["Condición de Ocupación", incendio.condicion_propietario or ""],
        ["Grupo Familiar Total", incendio.grupo_familiar_total or ""],
        ["Adultos", incendio.grupo_familiar_adultos or ""],
        ["Menores", incendio.grupo_familiar_menores or ""],
        ["Teléfono Contacto", incendio.telefono_contacto or ""],
    ]
    gf_table = Table(gf_data, colWidths=[120, 400])
    gf_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(gf_table)
    elements.append(Spacer(1, 12))



    # -------------------- CARACTERÍSTICAS DEL LUGAR --------------------
    elements.append(Paragraph("<b>Características del Lugar</b>", styles["Heading2"]))
    lugar_data = [
        [f"{check(servicio.lugar_casa)} Casa", f"{check(servicio.lugar_negocio)} Negocio"], 
        [f"{check(servicio.lugar_industria)} Industria", f"{check(servicio.lugar_est_educac)} Establecimiento Educacional"],
        [f"{check(servicio.lugar_depart)} Departamento",f"{check(servicio.lugar_edifpubl)} Edificio Público"],
        [f"{check(servicio.lugar_sitio_eriazo)} Sitio Eriazo", f"{check(servicio.lugar_via_publica)} Vía Pública"],
        [f"Otros: {servicio.lugar_otros or ''}", ""],
    ]


    lugar_table = Table(lugar_data, colWidths=[260, 260])
    lugar_table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black)]))
    elements.append(lugar_table)
    elements.append(Spacer(1, 12))


    # -------------------- FASES ALCANZADAS --------------------
    elements.append(Paragraph("<b>Fases Alcanzadas</b>", styles["Heading2"]))
    fase_data = [[
        f"{check(incendio.fase_ignicion)} Ignición",
        f"{check(incendio.fase_incremento_temp)} Incremento de Temperatura",
        f"{check(incendio.fase_libre_combustion)} Libre Combustión",
        f"{check(incendio.fase_latente_combustion)} Latente Combustión",
        f"{check(incendio.fase_decaimiento)} Decaimiento",
    ]]
    fase_table = Table(fase_data, colWidths=[70, 150, 100, 108, 92])
    fase_table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black)]))
    elements.append(fase_table)
    elements.append(Spacer(1, 40))

    # -------------------- TIPO DE CONSTRUCCIÓN --------------------
    tipocons = TipoConstruccion.objects.filter(informe=incendio).first()
    if tipocons:
        data_tipocons = [
            ["Pisos", tipocons.pisos or ""],
            ["Hormigón", check(tipocons.construccion_hormigon)],
            ["Acero", check(tipocons.construccion_acero)],
            ["Albañilería", check(tipocons.construccion_albanileria)],
            ["Madera", check(tipocons.construccion_madera)],
            ["Adobe", check(tipocons.construccion_adobe)],
            ["Prefabricada", check(tipocons.construccion_prefabricada)],
            ["Mixta", check(tipocons.construccion_mixta)],
            ["Otra", tipocons.construccion_otra_detalle or ""],
        ]
        table_tipocons = Table(data_tipocons, colWidths=[120, 400])
        table_tipocons.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
        elements.append(Paragraph("<b>Tipo de Construcción</b>", styles["Heading2"]))
        elements.append(table_tipocons)
        elements.append(Spacer(1, 12))

    # -------------------- LUGAR DE INICIO --------------------
    lugari = LugarInicio.objects.filter(informe=incendio).first()
    if lugari:
        data_lugari = [
            ["Pisos", lugari.pisos or ""],
            ["Dormitorio", check(lugari.lugar_dormitorio)],
            ["Living", check(lugari.lugar_living)],
            ["Comedor", check(lugari.lugar_comedor)],
            ["Cocina", check(lugari.lugar_cocina)],
            ["Baño", check(lugari.lugar_bano)],
            ["Bodega", check(lugari.lugar_bodega)],
            ["Otro Detalle", lugari.lugar_otro_detalle or ""],
        ]
        table_lugari = Table(data_lugari, colWidths=[120, 400])
        table_lugari.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))  
        elements.append(Paragraph("<b>Lugar de Inicio</b>", styles["Heading2"]))
        elements.append(table_lugari)
        elements.append(Spacer(1, 12))

    # -------------------- DATOS DEL VEHÍCULO --------------------
    vehiculos_inc = incendio.vehiculos.all()  # related_name="vehiculos" en VehiculoIncendio
    if vehiculos_inc.exists():
        elements.append(Paragraph("<b>Datos del Vehículo</b>", styles["Heading2"]))
        veh_data = [["Placa Patente", "Marca", "Modelo", "Lugar de Inicio del Fuego"]]
        for v in vehiculos_inc:
            veh_data.append([v.placa_patente or "", v.marca or "", v.modelo or "", v.lugar_ini or ""])
        veh_table = Table(veh_data, colWidths=[120, 120, 120, 160])
        veh_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black)
        ]))
        elements.append(veh_table)
        elements.append(Spacer(1, 12))

    # -------------------- DETALLES DE DAÑOS --------------------
    detdanos = DetalleDanos.objects.filter(informe=incendio).first()
    if detdanos:
        data_danos = [
            ["Vivienda (%)", f"{detdanos.vivienda or 0}%"],
            ["Enseres (%)", f"{detdanos.enseres or 0}%"],
            ["Vehículo (%)", f"{detdanos.vehiculo or 0}%"],
            ["Otros Daños", detdanos.otros_danos_detalle or ""],
        ]
        table_danos = Table(data_danos, colWidths=[120, 400])
        table_danos.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
        elements.append(Paragraph("<b>Detalle de Daños</b>", styles["Heading2"]))
        elements.append(table_danos)
        elements.append(Spacer(1, 12))

    # -------------------- TIPO DE INCENDIO --------------------
    tipoinc = TipoIncendio.objects.filter(informe=incendio).first()
    if tipoinc:
        tipo_data = [[
            f"{check(tipoinc.incendio_compartimental)} Compartimental",
            f"{check(tipoinc.incendio_estructural)} Estructural",
            f"{check(tipoinc.incendio_multicompartimental)} Multicompartimental",
        ]]
        tipo_table = Table(tipo_data, colWidths=[173, 173, 174])
        tipo_table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black)]))
        elements.append(Paragraph("<b>Tipo de Incendio</b>", styles["Heading2"]))
        elements.append(tipo_table)
        elements.append(Paragraph(f"Observaciones: {tipoinc.observaciones or ''}", styles["Normal"]))
        elements.append(Spacer(1, 80))


              

    # -------------------- LESIONADOS --------------------
    lesionados = servicio.lesionados.all()
    if lesionados.exists():
        elements.append(Paragraph("<b>Lesionados y/o Muertos </b>", styles["Heading2"]))
        les_data = [["Nombre", "RUN", "Sexo", "Edad", "Fallecido"]]
        for l in lesionados:
            les_data.append([
                l.nombre or "", l.run or "", l.sexo or "",
                str(l.edad or ""), "Sí" if l.fallecido else "No"
            ])
        les_table = Table(les_data, colWidths=[180, 100, 104, 68, 68])
        les_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black)
        ]))
        elements.append(les_table)
        elements.append(Spacer(1, 12))

    # -------------------- MATERIALES PELIGROSOS --------------------
    materiales = servicio.materiales.all()
    if materiales.exists():
        elements.append(Paragraph("<b> Materiales Peligrosos </b>", styles["Heading2"]))
        mat_data = [["Tipo", "Nombre", "Compañía", "Cantidad"]]
        for m in materiales:
            mat_data.append([m.get_tipo_display() or "", m.nombre or "", m.compania_distribuidora or "", m.cantidad or ""])
        mat_table = Table(mat_data, colWidths=[150, 150, 150, 70])
        mat_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black)
        ]))
        elements.append(mat_table)
        elements.append(Spacer(1, 12))

     # -------------------- GAS --------------------
    gases = incendio.gases.all()  # related_name="gases" en GasIncendio
    if gases.exists():
        elements.append(Paragraph("<b>Gas</b>", styles["Heading2"]))
        gas_data = [["Origen", "Cantidad"]]
        for g in gases:
            # Construye “Origen” según checkboxes activos
            origenes = []
            if g.cilindro: origenes.append("Cilindro")
            if g.estanque: origenes.append("Estanque")
            if g.caneria:  origenes.append("Cañería")
            origen_txt = ", ".join(origenes) if origenes else ""
            # Cantidad: muestra lo que aplique
            cantidades = []
            if g.cilindro and g.cantidad_cilindro is not None:
                cantidades.append(f"Cilindro: {g.cantidad_cilindro} Kgs")
            if g.estanque and g.cantidad_estanque is not None:
                cantidades.append(f"Estanque: {g.cantidad_estanque} Kgs/M³")
            cant_txt = "; ".join(cantidades)
            gas_data.append([origen_txt, cant_txt])
        gas_table = Table(gas_data, colWidths=[260, 260])
        gas_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black)
        ]))
        elements.append(gas_table)
        elements.append(Spacer(1, 12))






    # -------------------- CONCURRENCIA --------------------
    concurrencias = servicio.concurrencias.all()
    if concurrencias.exists():
        elements.append(Paragraph("<b>Concurrieron </b>", styles["Heading2"]))
        con_data = [["Tipo", "Procedencia", "Nº Móviles", "A Cargo"]]
        for c in concurrencias:
            con_data.append([c.get_tipo_display() or "", c.procedencia or "", str(c.num_moviles or ""), c.a_cargo or ""])
        con_table = Table(con_data, colWidths=[130, 130, 130, 130])
        con_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black)
        ]))
        elements.append(con_table)
        elements.append(Spacer(1, 12))

    # -------------------- SEGUROS --------------------
    seguros = servicio.seguros.all()
    if seguros.exists():
        seg_data = [["Compañía", "Especies Aseguradas"]]
        for s in seguros:
            seg_data.append([s.compania or "", s.especies_aseguradas or ""])
        seg_table = Table(seg_data, colWidths=[260, 260])
        seg_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black)
        ]))
        elements.append(Paragraph("<b>Seguros</b>", styles["Heading2"]))
        elements.append(seg_table)
        elements.append(Spacer(1, 12))



    from reportlab.platypus import Paragraph, Table, TableStyle, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from xml.sax.saxutils import escape

    styles = getSampleStyleSheet()
    # estilo para celdas con wrapping
    if "BodyCell" not in styles:
        styles.add(ParagraphStyle(
            name="BodyCell", parent=styles["Normal"],
            fontName="Helvetica", fontSize=9, leading=11, wordWrap="LTR"
        ))
    if "NumCell" not in styles:
        styles.add(ParagraphStyle(name="NumCell", parent=styles["BodyCell"], alignment=1))
    if "HeaderCell" not in styles:
        styles.add(ParagraphStyle(name="HeaderCell", parent=styles["BodyCell"], fontName="Helvetica", alignment=1))

    def H(t): return Paragraph(escape(t), styles["HeaderCell"])
    def C(v): return Paragraph(escape("" if v is None else str(v)), styles["BodyCell"])  # hará wrap y crecerá hacia abajo
    def N(v): return Paragraph("" if v in (None, "") else str(v), styles["NumCell"])

    afectados = incendio.afectados.all()
    if afectados.exists():
        elements.append(Paragraph("<b>Otras Personas Afectadas</b>", styles["Heading2"]))

        rows = [[H("Nombre"), H("RUN"), H("Tipo"), H("Adultos"), H("Menores"),
                H("Vivienda"), H("Enseres"), H("Vehículos"), H("Dirección")]]

        for a in afectados:
            rows.append([
                C(a.nombre),                          # << wrap + altura dinámica
                C(a.run),
                C(a.get_tipo_display() if a.tipo else ""),
                N(a.adultos if a.adultos is not None else ""),
                N(a.menores if a.menores is not None else ""),
                N(f"{(a.danos_vivienda or 0):.2f}%"),
                N(f"{(a.danos_enseres or 0):.2f}%"),
                N(f"{(a.danos_vehiculos or 0):.2f}%"),
                C(a.direccion),                       # << wrap + altura dinámica
            ])

        table = Table(rows, colWidths=[86, 60, 60, 42, 45, 45, 45, 50, 89])  # mismo ancho; crecerá en ALTURA
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID",       (0, 0), (-1, -1), 0.5, colors.black),
            ("VALIGN",     (0, 0), (-1, -1), "TOP"),   # que empiece arriba al crecer
            ("LEFTPADDING",(0, 0), (-1, -1), 3),
            ("RIGHTPADDING",(0, 0), (-1, -1), 3),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 2),
        ]))

        elements.append(table)
        elements.append(Spacer(1, 12))



    # -------------------- USO EXCLUSIVO DEL DET (D.I.I.) --------------------
    from reportlab.platypus import Paragraph, Table, TableStyle, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib import colors
    from xml.sax.saxutils import escape

    styles = getSampleStyleSheet()

    # Estilos compactos para celdas (permiten wrap)
    if "DetLabel" not in styles:
        styles.add(ParagraphStyle(
            name="DetLabel", parent=styles["Normal"],
            fontName="Helvetica", fontSize=9, leading=11, alignment=TA_LEFT
        ))
    if "DetValue" not in styles:
        styles.add(ParagraphStyle(
            name="DetValue", parent=styles["Normal"],
            fontName="Helvetica", fontSize=9, leading=11, alignment=TA_LEFT
        ))

    def L(txt):  # label
        return Paragraph(escape(str(txt) if txt is not None else ""), styles["DetLabel"])

    def V(val):  # value
        return Paragraph(escape("" if val is None else str(val)), styles["DetValue"])

    def SINO(flag):  # Sí/No
        return "Sí" if bool(flag) else "No"

    dii = getattr(incendio, "det", None)  # related_name="det" en IncendioDet
    if dii:
        elements.append(Paragraph("<b>USO EXCLUSIVO DEL DET (D.I.I.)</b>", styles["Heading2"]))

        dii_data_1 = [
            [L("Investigado por"),                                 V(dii.investigado_por)],
            [L("Fecha"),                                           V(dii.fecha.strftime("%d-%m-%Y") if dii.fecha else "")],
            [L("Hora Llegada Primer Carro"),                       V(dii.hora_llegada_primer_carro.strftime("%H:%M") if dii.hora_llegada_primer_carro else "")],
            [L("Hora Inicio"),                                     V(dii.hora_inicio.strftime("%H:%M") if dii.hora_inicio else "")],
            [L("Hora Final"),                                      V(dii.hora_final.strftime("%H:%M") if dii.hora_final else "")],
            [L("A Cargo De"),                                      V(dii.a_cargo_de)],
            [L("Si no asiste 1-8, oficial/voluntario que realiza la investigación"),
                                                                V(dii.nombre_oficial)],
            [L("Causa"),                                           V(dii.causa)],
            [L("Evidencia con Fotografías"),                       V(SINO(dii.fotografias))],
            [L("Evidencia con Muestras"),                          V(SINO(dii.muestras))],
            [L("Evidencia con Video(s)"),                          V(SINO(dii.videos))],
            [L("Otras Evidencias"),                                V(SINO(dii.otros))],
            [L("Especificar"),                                     V(dii.especificar)],
        ]

        # Ajusta si necesitas más ancho para la columna de etiquetas
        dii_table_1 = Table(
            dii_data_1,
            colWidths=[170, 350],     # ? sube/baja 1ª col si la etiqueta es muy larga
            splitByRow=1              # permite partir filas en salto de página
        )

        dii_table_1.setStyle(TableStyle([
            ("BACKGROUND",  (0, 0), (0, -1), colors.lightgrey),
            ("GRID",        (0, 0), (-1, -1), 0.5, colors.black),
            ("VALIGN",      (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING",(0, 0), (-1, -1), 4),
            ("TOPPADDING",  (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 2),
            ("WORDWRAP",    (0, 0), (-1, -1), True),  # refuerzo; Paragraph ya hace wrap
        ]))

        elements.append(dii_table_1)
        elements.append(Spacer(1, 12))

    # Asistencia
    asistencias = servicio.asistencias.all()
    elements.append(Paragraph( "<b> Asistencias </b>", styles["Heading2"]))
    if asistencias:
        asis_data = [["Compañía", "Unidad", "Hr. 6-3", "Hr. 6-9", "Hr. 6-10"]]
        for a in asistencias:
            asis_data.append([
                a.compania or "", a.unidad or "",
                a.hr63.strftime("%d-%m-%Y %H:%M") if a.hr63 else "",
                a.hr69.strftime("%d-%m-%Y %H:%M") if a.hr69 else "",
                a.hr610.strftime("%d-%m-%Y %H:%M") if a.hr610 else "",
            ])
        asis_table = Table(asis_data, colWidths=[120, 100, 100, 100, 100])
        asis_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ]))
        elements.append(asis_table)
    elements.append(Spacer(1, 12))        




    # -------------------- RESPONSABLES --------------------
    from reportlab.platypus import Paragraph, Table, TableStyle, Spacer
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib import colors
    from xml.sax.saxutils import escape

    styles = getSampleStyleSheet()
    cell_lbl = ParagraphStyle("cell_lbl", parent=styles["Normal"],
                            fontName="Helvetica", fontSize=9, leading=11, alignment=TA_LEFT)
    cell_val = ParagraphStyle("cell_val", parent=styles["Normal"],
                            fontName="Helvetica", fontSize=9, leading=11, alignment=TA_LEFT)

    def L(t): return Paragraph(escape(str(t) if t is not None else ""), cell_lbl)
    def V(v): return Paragraph(escape("" if v in (None, "") else str(v)), cell_val)

    elements.append(Paragraph("<b>Responsables</b>", styles["Heading2"]))

    of = getattr(servicio, "oficial_a_cargo", None)
    es = getattr(servicio, "estadistica", None)

    data_resp = [
        [L("Oficial a Cargo"), V(getattr(of, "nombre", "") or ""),
        L("Grado"),           V(getattr(of, "grado", "") or ""),
        L("Compañía"),        V(getattr(of, "compania", "") or "")],
        [L("Tomo Estadísticas"), V(getattr(es, "nombre", "") or ""),
        L("Grado"),             V(getattr(es, "grado", "") or ""),
        L("Compañía"),          V(getattr(es, "compania", "") or "")],
    ]

    resp_table = Table(
        data_resp,
        colWidths=[100, 150, 40, 100, 60, 70],
        splitByRow=1
    )

    # Columnas 1, 3 y 5 (0, 2, 4 en índice) en gris, sin negrita
    resp_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),

        # Fondo gris para columnas de etiquetas (sin negrita)
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("BACKGROUND", (2, 0), (2, -1), colors.lightgrey),
        ("BACKGROUND", (4, 0), (4, -1), colors.lightgrey),
    ]))

    elements.append(resp_table)
    elements.append(Spacer(1, 12))

    # -------------------- VOLUNTARIOS LESIONADOS (CONSTANCIA) --------------------
    try:
        vol_qs = servicio.voluntarios.all()
    except AttributeError:
        try:
            vol_qs = servicio.constanciavoluntario_set.all()
        except AttributeError:
            vol_qs = ConstanciaVoluntario.objects.filter(informe=servicio)

    if vol_qs.exists():
        elements.append(Paragraph("<b>Constancia de Voluntario(s) Lesionado(s)</b>", styles["Heading2"]))
        vol_data = [["Nombre", "Compañía", "Nº Registro"]]
        for v in vol_qs:
            vol_data.append([v.nombre or "", v.compania or "", v.numero_registro or ""])
        vol_table = Table(vol_data, colWidths=[200, 200, 120], repeatRows=1)
        vol_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ]))
        elements.append(vol_table)
        elements.append(Spacer(1, 12))



    # -------------------- CONSTANCIA POLICIAL --------------------
    const = getattr(servicio, "constancia_policial", None)
    if const:
        elements.append(Paragraph("<b>Constancia Policial</b>", styles["Heading2"]))
        const_data = [
            ["Comisaría", getattr(const, "comisaria", "") or ""],
            ["Libro Nº", getattr(const, "libro_numero", "") or ""],
            ["Hoja Nº", getattr(const, "hoja_numero", "") or ""],
            ["Párrafo", getattr(const, "parrafo", "") or ""],
            ["Constancia dejada por", getattr(const, "constancia_dejada_por", "") or ""],
            ["Cargo", getattr(const, "cargo", "") or ""],
            ["Fecha", const.fecha.strftime("%d-%m-%Y") if const.fecha else ""],
        ]
        const_table = Table(const_data, colWidths=[120, 400])
        const_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ]))

        elements.append(const_table)
        elements.append(Spacer(1, 36))

    # -------------------- RESUMEN DEL ACTO --------------------
    elements.append(Paragraph("<b>Resumen del Acto</b>", styles["Heading2"]))
    elements.append(Paragraph(servicio.resumen or "", styles["Normal"]))
    elements.append(Spacer(1, 200))

    # --- Firma Oficial ---
    from reportlab.platypus.flowables import HRFlowable
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle

    firma_style = ParagraphStyle(
        "FirmaCaption",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontName="Helvetica",
        fontSize=10
    )

    elements.append(Spacer(1, 36))  # espacio antes de la firma
    elements.append(HRFlowable(
        width="60%",         # ancho de la línea (puedes usar 180 o 200 también)
        thickness=1,         # grosor
        color=colors.black,
        hAlign="CENTER",
        spaceBefore=0,
        spaceAfter=2
    ))
    elements.append(Paragraph("FIRMA OFICIAL", firma_style))
    elements.append(Spacer(1, 12))



    # -------------------- GENERAR PDF --------------------
    doc.build(elements)
    return response



class ElecciondeinformesView(LoginRequiredMixin,  TemplateView):
    template_name = 'informes/eleccioninformes.html'

    @method_decorator(csrf_exempt)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)
    
    def get(self, request, *args, **kwargs):
        request.user.get_group_session()
        return super().get(request, *args, **kwargs)



    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Listado de Informes'
        
        return context
    


from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_GET
from django.urls import reverse
from core.erp.models import InformeServicio

@login_required
@require_GET
def informes_quicksearch_correlativo(request):
    q = (request.GET.get('q') or '').strip()
    data = []
    if q:
        qs = (
            InformeServicio.objects
            .select_related('informeincendio', 'informerescate')
            .filter(correlativo__icontains=q)
            .order_by('-id')[:20]
        )
        for obj in qs:
            tipo = 'incendio' if hasattr(obj, 'informeincendio') else 'rescate' if hasattr(obj, 'informerescate') else ''
            pdf_url = None
            if tipo == 'incendio':
                pdf_url = reverse('erp:informe_incendio_pdf', args=[obj.informeincendio.id])
            elif tipo == 'rescate':
                pdf_url = reverse('erp:informe_rescate_pdf', args=[obj.informerescate.id])
            data.append({
                'id': obj.id,
                'correlativo': obj.correlativo or '',
                'tipo': tipo,
                'pdf_url': pdf_url,
            })
    return JsonResponse(data, safe=False)
