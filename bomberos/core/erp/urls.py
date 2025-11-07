from django.urls import path

from core.erp.views.dashboard.views import *
from core.erp.views.compania.views import *
from core.erp.views.clavesactos.views import *
from core.erp.views.informes.views import *
from core.erp.views.informes.views import informes_quicksearch_correlativo

app_name = 'erp'

urlpatterns = [   
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('informes/eleccioninformes/', ElecciondeinformesView.as_view(), name='eleccioninformes'),

    #urldecompania
    path('compania/list', CompaniaListView.as_view(), name='compania_list'),
    path('compania/add', CompaniaCreateView.as_view(), name='compania_create'),
    path('compania/update/<str:pk>/', CompaniaUpdateView.as_view(), name='compania_update'),
    path('compania/delete/<str:pk>/', CompaniaDeleteView.as_view(), name='compania_delete'),

    # urls de clavesactos
    path('clavesactos/list', ClavesActosListView.as_view(), name='clavesactos_list'),
    path('clavesactos/add', ClavesActosCreateView.as_view(), name='clavesactos_create'),
    path('clavesactos/update/<str:pk>/', ClavesActosUpdateView.as_view(), name='clavesactos_update'),
    path('clavesactos/delete/<str:pk>/', ClavesActosDeleteView.as_view(), name='clavesactos_delete'),


    # informes
    path("informes/rescate/create/", InformeRescateCreateView.as_view(), name="informe_rescate_create"),
    path("informes/incendio/create/", InformeIncendioCreateView.as_view(), name="informe_incendio_create"),
    path('informes/list/', InformeListView.as_view(), name='informes_list'),
    path('informes/Borrador/', InformeListBorradorView.as_view(), name='informesborrador_list'),
    path("informes/rescate/pdf/<int:pk>/", informe_rescate_pdf, name="informe_rescate_pdf"),
    path("informes/incendio/pdf/<int:pk>/", informe_incendio_pdf, name="informe_incendio_pdf"),
    path('informes/delete/<str:pk>/', InformeDeleteView.as_view(), name='informe_delete'),
    path('informes/quicksearch-correlativo/', informes_quicksearch_correlativo, name='informes_quicksearch_correlativo'),
    path('informes/rescate/update/<int:pk>/', InformeRescateUpdateView.as_view(), name='informe_rescate_update'),
    path('informes/incendio/update/<int:pk>/', InformeIncendioUpdateView.as_view(), name='informe_incendio_update'),


    

]