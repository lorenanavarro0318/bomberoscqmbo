from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.views.decorators.http import require_GET
from django.urls import reverse    
from django.db.models import Q

from core.erp.forms import ClavesActosForm, ClavesActosFormEdit
from core.erp.mixins import ValidatePermissionRequiredMixin
from core.erp.models import ClavesActos


class ClavesActosListView(LoginRequiredMixin, ValidatePermissionRequiredMixin, ListView):
    model = ClavesActos
    template_name = 'clavesactos/list.html'
    permission_required = 'view_clavesactos'

    @method_decorator(csrf_exempt)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        data = {}
        try:
            action = request.POST['action']
            if action == 'searchdata':
                data = []
                for i in ClavesActos.objects.all():
                    data.append(i.toJSON())
            else:
                data['error'] = 'Ha ocurrido un error'
        except Exception as e:
            data['error'] = str(e)
        return JsonResponse(data, safe=False)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Listado de Claves de Acto'
        context['create_url'] = reverse_lazy('erp:clavesactos_create')
        context['list_url'] = reverse_lazy('erp:clavesactos_list')
        context['entity'] = 'Claves de Acto'
        return context


class ClavesActosCreateView(LoginRequiredMixin, ValidatePermissionRequiredMixin, CreateView):
    model = ClavesActos
    form_class = ClavesActosForm
    template_name = 'clavesactos/create.html'
    success_url = reverse_lazy('erp:clavesactos_list')
    permission_required = 'add_clavesactos'
    url_redirect = success_url

    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        data = {}
        try:
            action = request.POST['action']
            if action == 'add':
                form = self.get_form()
                data = form.save()
            else:
                data['error'] = 'No ha ingresado a ninguna opción'
        except Exception as e:
            data['error'] = str(e)
        return JsonResponse(data)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Creación de Clave de acto'
        context['entity'] = 'Claves de acto'
        context['list_url'] = self.success_url
        context['action'] = 'add'
        return context


class ClavesActosUpdateView(LoginRequiredMixin, ValidatePermissionRequiredMixin, UpdateView):
    model = ClavesActos
    form_class = ClavesActosFormEdit
    template_name = 'clavesactos/create.html'
    success_url = reverse_lazy('erp:clavesactos_list')
    permission_required = 'change_clavesactos'
    url_redirect = success_url

    def dispatch(self, request, *args, **kwargs):
        self.object = self.get_object()
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        data = {}
        try:
            action = request.POST['action']
            if action == 'edit':
                form = self.get_form()
                data = form.save()
            else:
                data['error'] = 'No ha ingresado a ninguna opción'
        except Exception as e:
            data['error'] = str(e)
        return JsonResponse(data)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Edición de Clave de acto'
        context['entity'] = 'Claves de acto'
        context['list_url'] = self.success_url
        context['action'] = 'edit'
        return context


class ClavesActosDeleteView(LoginRequiredMixin, ValidatePermissionRequiredMixin, DeleteView):
    model = ClavesActos
    template_name = 'clavesactos/delete.html'
    success_url = reverse_lazy('erp:clavesactos_list')
    permission_required = 'delete_clavesactos'
    url_redirect = success_url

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
        context['title'] = 'Eliminación de Clave de acto'
        context['entity'] = 'Claves de acto'
        context['list_url'] = self.success_url
        return context


