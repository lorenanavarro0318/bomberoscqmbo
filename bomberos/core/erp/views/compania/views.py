from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from core.erp.forms import CompaniaForm, CompaniaFormEdit
from core.erp.mixins import ValidatePermissionRequiredMixin
from core.erp.models import Compania


class CompaniaListView(LoginRequiredMixin, ValidatePermissionRequiredMixin, ListView):
    model = Compania
    template_name = 'compania/list.html'
    permission_required = 'view_compania'

    @method_decorator(csrf_exempt)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        data = {}
        try:
            action = request.POST['action']
            if action == 'searchdata':
                data = []
                for i in Compania.objects.all():
                    data.append(i.toJSON())
            else:
                data['error'] = 'Ha ocurrido un error'
        except Exception as e:
            data['error'] = str(e)
        return JsonResponse(data, safe=False)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Listado de Compañias'
        context['create_url'] = reverse_lazy('erp:compania_create')
        context['list_url'] = reverse_lazy('erp:compania_list')
        context['entity'] = 'Compañias'
        return context

class CompaniaCreateView(LoginRequiredMixin, ValidatePermissionRequiredMixin, CreateView):
    model = Compania
    form_class = CompaniaForm
    template_name = 'compania/create.html'
    success_url = reverse_lazy('erp:compania_list')
    permission_required = 'add_compania'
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
        context['title'] = 'Creación de Compañia'
        context['entity'] = 'Compañias'
        context['list_url'] = self.success_url
        context['action'] = 'add'
        return context
    
class CompaniaUpdateView(LoginRequiredMixin, ValidatePermissionRequiredMixin, UpdateView):
    model = Compania
    form_class = CompaniaFormEdit
    template_name = 'compania/create.html'
    success_url = reverse_lazy('erp:compania_list')
    permission_required = 'change_compania'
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
        context['title'] = 'Edición de Compañia'
        context['entity'] = 'Compañias'
        context['list_url'] = self.success_url
        context['action'] = 'edit'
        return context
    
class CompaniaDeleteView(LoginRequiredMixin, ValidatePermissionRequiredMixin, DeleteView):
    model = Compania
    template_name = 'compania/delete.html'
    success_url = reverse_lazy('erp:compania_list')
    permission_required = 'delete_compania'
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
        context['title'] = 'Eliminación de Compañia'
        context['entity'] = 'Compañias'
        context['list_url'] = self.success_url
        return context