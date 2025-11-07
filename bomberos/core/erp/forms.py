from django.forms import ModelForm, TextInput, Textarea
from core.erp.models import Compania
from core.erp.models import *



class CompaniaForm(ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['nombre'].widget.attrs['autofocus'] = True

    class Meta:
        model = Compania
        fields = '__all__'
        widgets = {
            'nombre': TextInput(attrs={'placeholder': 'Ingrese un nombre'}),
        }

    def save(self, commit=True):
        data = {}
        try:
            if self.is_valid():
                instance = super().save(commit=commit)
                # retornamos diccionario serializable
                data = instance.toJSON()
            else:
                data['error'] = self.errors
        except Exception as e:
            data['error'] = str(e)
        return data


class CompaniaFormEdit(ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['nombre'].widget.attrs['autofocus'] = True

    class Meta:
        model = Compania
        fields = '__all__'
        widgets = {
            'nombre': TextInput(attrs={'placeholder': 'Ingrese un nombre'}),
        }

    def save(self, commit=True):
        data = {}
        try:
            if self.is_valid():
                instance = super().save(commit=commit)
                # retornamos diccionario serializable
                data = instance.toJSON()
            else:
                data['error'] = self.errors
        except Exception as e:
            data['error'] = str(e)
        return data


class ClavesActosForm(ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Autofocus en la clave
        self.fields['clave'].widget.attrs['autofocus'] = True

    class Meta:
        model = ClavesActos
        fields = '__all__'
        widgets = {
            'clave': TextInput(attrs={
                'placeholder': 'Ej.: 10-0-1',
            }),
            'significado': Textarea(attrs={
                'placeholder': 'Ingrese la descripción/definición de la clave…',
                'rows': 3,
            }),
        }

    def save(self, commit=True):
        data = {}
        try:
            if self.is_valid():
                instance = super().save(commit=commit)
                data = instance.toJSON()  # debe existir toJSON() en el modelo
            else:
                data['error'] = self.errors
        except Exception as e:
            data['error'] = str(e)
        return data


class ClavesActosFormEdit(ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['clave'].widget.attrs['autofocus'] = True

    class Meta:
        model = ClavesActos
        fields = '__all__'
        widgets = {
            'clave': TextInput(attrs={
                'placeholder': 'Ej.: 10-0-1',
            }),
            'significado': Textarea(attrs={
                'placeholder': 'Ingrese la descripción/definición de la clave…',
                'rows': 3,
            }),
        }

    def save(self, commit=True):
        data = {}
        try:
            if self.is_valid():
                instance = super().save(commit=commit)
                data = instance.toJSON()
            else:
                data['error'] = self.errors
        except Exception as e:
            data['error'] = str(e)
        return data


    
from django import forms
from django.forms import inlineformset_factory
from core.erp.models import (
    InformeServicio, InformeRescate, InformeIncendio,
    VehiculoInvolucrado, Conductores, MaterialPeligroso, Lesionado, Seguro, RescateDet,
    ConstanciaPolicial,ConstanciaVoluntario, TipoConstruccion, LugarInicio, VehiculoIncendio, DetalleDanos,
    TipoIncendio, Afectado, IncendioDet,
)



from django import forms
from django.utils import timezone


class InformeServicioForm(forms.ModelForm):
    fecha_creacion = forms.DateTimeField(
        required=True,
        input_formats=[
            '%Y-%m-%dT%H:%M',
            '%Y-%m-%d %H:%M',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%d %H:%M:%S',
        ],
        widget=forms.DateTimeInput(
            attrs={
                'type': 'datetime-local',
                'class': 'form-control',
                'id': 'id_fecha_creacion',
                'step': '60',
            },
            format='%Y-%m-%dT%H:%M',
        ),
    )

    class Meta:
        model = InformeServicio
        fields = '__all__'



class InformeRescateForm(forms.ModelForm):
    class Meta:
        model = InformeRescate
        fields = '__all__'
        exclude = ('informe',)


class InformeIncendioForm(forms.ModelForm):
    class Meta:
        model = InformeIncendio
        fields = '__all__'
        exclude = ('informe',)


# 🚗 Vehículos involucrados
class VehiculoInvolucradoForm(forms.ModelForm):
    class Meta:
        model = VehiculoInvolucrado
        fields = ['placa_patente', 'marca', 'modelo', 'cantidad_ocupantes', 'dano', 'inc_origen']
        widgets = {
            'placa_patente': forms.TextInput(attrs={'class': 'form-control'}),
            'marca': forms.TextInput(attrs={'class': 'form-control'}),
            'modelo': forms.TextInput(attrs={'class': 'form-control'}),
            'cantidad_ocupantes': forms.NumberInput(attrs={'class': 'form-control'}),
            'dano': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'inc_origen': forms.TextInput(attrs={'class': 'form-control'}),
        }


# Formset de vehículos
VehiculoFormSet = inlineformset_factory(
    InformeRescate,
    VehiculoInvolucrado,
    form=VehiculoInvolucradoForm,
    extra=1,
    can_delete=True,
    validate_min=False,
    validate_max=False
)


#Conductores
class ConductorForm(forms.ModelForm):
    class Meta:
        model = Conductores
        fields = ['nombre', 'rut']


ConductorFormSet = inlineformset_factory(
    InformeRescate,
    Conductores,
    form=ConductorForm,
    extra=1,
    can_delete=True,
    validate_min=False,
    validate_max=False
)


class MaterialForm(forms.ModelForm):
    class Meta:
        model = MaterialPeligroso
        fields = ['tipo', 'nombre', 'compania_distribuidora', 'cantidad']
        widgets = {
            'tipo': forms.Select(attrs={'class': 'form-control'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'compania_distribuidora': forms.TextInput(attrs={'class': 'form-control'}),
            'cantidad': forms.TextInput(attrs={'class': 'form-control'}),
        }

MaterialFormSet = inlineformset_factory(
    InformeServicio,
    MaterialPeligroso,
    form=MaterialForm,
    extra=1,
    can_delete=True,
    validate_min=False,
    validate_max=False
)

# Lesionados
class LesionadoForm(forms.ModelForm):
    class Meta:
        model = Lesionado
        fields = ['nombre', 'run', 'sexo', 'edad', 'vehiculo', 'fallecido', 'lesionado']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'run': forms.TextInput(attrs={'class': 'form-control'}),
            'sexo': forms.TextInput(attrs={'class': 'form-control'}),
            'edad': forms.NumberInput(attrs={'class': 'form-control'}),
            'vehiculo': forms.TextInput(attrs={'class': 'form-control'}),
            'fallecido': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'lesionado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

LesionadoFormSet = inlineformset_factory(
    InformeServicio,   #el FK es a InformeServicio
    Lesionado,
    form=LesionadoForm,
    extra=1,
    can_delete=True,
    validate_min=False,
    validate_max=False
)


# Seguros
class SeguroForm(forms.ModelForm):
    class Meta:
        model = Seguro
        fields = ['compania', 'especies_aseguradas']
        widgets = {
            'compania': forms.TextInput(attrs={'class': 'form-control'}),
            'especies_aseguradas': forms.TextInput(attrs={'class': 'form-control'}),
            
        }

SeguroFormSet = inlineformset_factory(
    InformeServicio,   #FK es a InformeServicio
    Seguro,
    form=SeguroForm,
    extra=1,
    can_delete=True,
    validate_min=False,
    validate_max=False
)


class RescateDetForm(forms.ModelForm):
    class Meta:
        model = RescateDet
        fields = [
            'investigado_por', 'fecha', 'hora_inicio', 'hora_final',
            'hora_llegada_primer_carro', 'a_cargo_de',
            'causa_vehiculo_1', 'causa_vehiculo_2',
            'fotografias', 'muestras', 'videos', 'otros', 'especificar'
        ]
        widgets = {
            'investigado_por': forms.TextInput(attrs={'class': 'form-control'}),
            'fecha': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'hora_inicio': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'hora_final': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'hora_llegada_primer_carro': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'a_cargo_de': forms.TextInput(attrs={'class': 'form-control'}),
            'causa_vehiculo_1': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'causa_vehiculo_2': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'especificar': forms.TextInput(attrs={'class': 'form-control'}),
        }



class AsistenciaForm(forms.ModelForm):
    class Meta:
        model = Asistencia
        fields = ['compania', 'unidad', 'hr63', 'hr69', 'hr610']
        widgets = {
            'compania': forms.TextInput(attrs={'class': 'form-control'}),
            'unidad': forms.TextInput(attrs={'class': 'form-control'}),
            'hr63': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'hr69': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'hr610': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),        }

AsistenciaFormSet = inlineformset_factory(
    InformeServicio,   
    Asistencia,
    form=AsistenciaForm,
    extra=1,
    can_delete=True,
    validate_min=False,
    validate_max=False
)


class ConcurrenciaForm(forms.ModelForm):
    class Meta:
        model = Concurrencia
        fields = ['tipo', 'procedencia', 'num_moviles', 'a_cargo']
        widgets = {
            'tipo': forms.Select(attrs={'class': 'form-control'}),
            'procedencia': forms.TextInput(attrs={'class': 'form-control'}),
            'num_moviles': forms.NumberInput(attrs={'class': 'form-control'}),
            'a_cargo': forms.TextInput(attrs={'class': 'form-control'}),
        }

ConcurrenciaFormSet = inlineformset_factory(
    InformeServicio,   
    Concurrencia,
    form=ConcurrenciaForm,
    extra=1,
    can_delete=True,
    validate_min=False,
    validate_max=False
)

class OficialACargoForm(forms.ModelForm):
    class Meta:
        model = OficialACargo
        fields = ["nombre", "grado", "compania"]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "grado": forms.TextInput(attrs={"class": "form-control"}),
            "compania": forms.TextInput(attrs={"class": "form-control"}),
        }


class EstadisticaForm(forms.ModelForm):
    class Meta:
        model = Estadistica
        fields = ["nombre", "grado", "compania"]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "grado": forms.TextInput(attrs={"class": "form-control"}),
            "compania": forms.TextInput(attrs={"class": "form-control"}),
        }



class ConstanciaVoluntarioForm(forms.ModelForm):
    class Meta:
        model = ConstanciaVoluntario
        fields = ['nombre', 'compania', 'numero_registro']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'compania': forms.TextInput(attrs={'class': 'form-control'}),
            'numero_registro': forms.TextInput(attrs={'class': 'form-control'}),
        }

ConstanciaVoluntarioFormSet = inlineformset_factory(
    InformeServicio,
    ConstanciaVoluntario,
    form=ConstanciaVoluntarioForm,
    extra=1,
    can_delete=True,
    validate_min=False,
    validate_max=False
)

class ConstanciaPolicialForm(forms.ModelForm):
    class Meta:
        model = ConstanciaPolicial
        fields = [
            'comisaria', 'libro_numero', 'hoja_numero',
            'parrafo', 'constancia_dejada_por', 'cargo', 'fecha'
        ]
        widgets = {
            'comisaria': forms.TextInput(attrs={'class': 'form-control'}),
            'libro_numero': forms.TextInput(attrs={'class': 'form-control'}),
            'hoja_numero': forms.TextInput(attrs={'class': 'form-control'}),
            'parrafo': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'constancia_dejada_por': forms.TextInput(attrs={'class': 'form-control'}),
            'cargo': forms.TextInput(attrs={'class': 'form-control'}),
            'fecha': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }
        
        
        
class TipoConstruccionForm(forms.ModelForm):
    class Meta:
        model = TipoConstruccion
        fields = [
            'pisos',
            'construccion_hormigon',
            'construccion_acero',
            'construccion_albanileria',
            'construccion_madera',
            'construccion_adobe',
            'construccion_prefabricada',
            'construccion_mixta',
            'construccion_otra_detalle',
        ]
        widgets = {
            'pisos': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'construccion_hormigon': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'construccion_acero': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'construccion_albanileria': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'construccion_madera': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'construccion_adobe': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'construccion_prefabricada': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'construccion_mixta': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'construccion_otra_detalle': forms.TextInput(attrs={'class': 'form-control'}),
        }
        
        
class LugarInicioForm(forms.ModelForm):
    class Meta:
        model = LugarInicio
        fields = [
            'pisos',
            'lugar_dormitorio',
            'lugar_living',
            'lugar_comedor',
            'lugar_cocina',
            'lugar_bano',
            'lugar_bodega',
            'lugar_otro_detalle',
        ]
        widgets = {
            'pisos': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'lugar_dormitorio': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'lugar_living': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'lugar_comedor': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'lugar_cocina': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'lugar_bano': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'lugar_bodega': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'lugar_otro_detalle': forms.TextInput(attrs={'class': 'form-control'}),
        }



# 🚗 Vehículos involucrados
class VehiculoIncendioForm(forms.ModelForm):
    class Meta:
        model = VehiculoIncendio
        fields = ['placa_patente', 'marca', 'modelo', 'lugar_ini']
        widgets = {
            'placa_patente': forms.TextInput(attrs={'class': 'form-control'}),
            'marca': forms.TextInput(attrs={'class': 'form-control'}),
            'modelo': forms.TextInput(attrs={'class': 'form-control'}),
            'lugar_ini': forms.TextInput(attrs={'class': 'form-control'}),
        }


# Formset de vehículos
VehiculoIncendioFormSet = inlineformset_factory(
    InformeIncendio,
    VehiculoIncendio,
    form=VehiculoIncendioForm,
    extra=1,
    can_delete=True,
    validate_min=False,
    validate_max=False
)


class DetalleDanosForm(forms.ModelForm):
    class Meta:
        model = DetalleDanos
        fields = [
            'vivienda',
            'enseres',
            'vehiculo',
            'otros_danos_detalle',
        ]
        widgets = {
            'vivienda': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'enseres': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'vehiculo': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'otros_danos_detalle': forms.TextInput(attrs={'class': 'form-control'}),
        }


class TipoIncendioForm(forms.ModelForm):
    class Meta:
        model = TipoIncendio
        fields = [
            'incendio_compartimental',
            'incendio_estructural',
            'incendio_multicompartimental',
            'observaciones',
        ]
        widgets = {
            'incendio_compartimental': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'incendio_estructural': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'incendio_multicompartimental': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'observaciones': forms.TextInput(attrs={'class': 'form-control'}),
        }
        
        

# afectados
class AfectadoForm(forms.ModelForm):
    class Meta:
        model = Afectado
        fields = ['nombre', 'run', 'tipo', 'direccion', 'adultos', 'menores', 'danos_vivienda', 'danos_enseres', 'danos_vehiculos']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'run': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo': forms.Select(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control'}),
            'adultos': forms.NumberInput(attrs={'class': 'form-check-input'}),
            'menores': forms.NumberInput(attrs={'class': 'form-check-input'}),
            'danos_vivienda': forms.NumberInput(attrs={'class': 'form-control'}),
            'danos_enseres': forms.NumberInput(attrs={'class': 'form-control'}),
            'danos_vehiculos': forms.NumberInput(attrs={'class': 'form-control'}),
        }

AfectadoFormSet = inlineformset_factory(
    InformeIncendio,   
    Afectado,
    form=AfectadoForm,
    extra=1,
    can_delete=True,
    validate_min=False,
    validate_max=False
)



class IncendioDetForm(forms.ModelForm):
    class Meta:
        model = IncendioDet
        fields = [
            'investigado_por', 'fecha', 'hora_inicio', 'hora_final',
            'hora_llegada_primer_carro', 'a_cargo_de',
            'nombre_oficial', 'causa',
            'fotografias', 'muestras', 'videos', 'otros', 'especificar'
        ]
        widgets = {
            'investigado_por': forms.TextInput(attrs={'class': 'form-control'}),
            'fecha': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'hora_inicio': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'hora_final': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'hora_llegada_primer_carro': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'a_cargo_de': forms.TextInput(attrs={'class': 'form-control'}),
            'nombre_oficial': forms.TextInput(attrs={'class': 'form-control'}),
            'causa': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'especificar': forms.TextInput(attrs={'class': 'form-control'}),
        }

# forms.py
from django import forms
from core.erp.models import GasIncendio

class GasIncendioForm(forms.ModelForm):
    class Meta:
        model = GasIncendio
        fields = [
            "cilindro", "cantidad_cilindro", "unidades_cilindro",
            "estanque", "cantidad_estanque", "unidades_estanque",
            "caneria",
        ]
        labels = {
            "cilindro": "Cilindro",
            "cantidad_cilindro": "Cantidad (Kgs)",
            "unidades_cilindro": "Unidades de cilindro",
            "estanque": "Estanque",
            "cantidad_estanque": "Cantidad (Kgs/M³)",
            "unidades_estanque": "Unidades de estanque",
            "caneria": "Cañería",
        }
        widgets = {
            "cilindro": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "cantidad_cilindro": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Ej. 45.5",
                "step": "0.01",
            }),
            "unidades_cilindro": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Ej. 2",
                "min": "0",
                "step": "1",
            }),
            "estanque": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "cantidad_estanque": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Ej. 12.5",
                "step": "0.01",
            }),
            "unidades_estanque": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Ej. 1",
                "min": "0",
                "step": "1",
            }),
            "caneria": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }