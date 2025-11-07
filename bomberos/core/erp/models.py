from django.db import models
from django.forms import model_to_dict
from django.utils.translation import gettext_lazy as _
from django.conf import settings

class Comuna(models.Model):
    nombre = models.CharField(max_length=120, unique=True)

    class Meta:
        verbose_name = "Comuna"
        verbose_name_plural = "Comunas"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Compania(models.Model):
    nombre = models.CharField(max_length=150, unique=True)
    rut = models.CharField("RUT", max_length=12, unique=True, db_index=True)
    direccion = models.CharField(max_length=200)
    telefono = models.CharField(max_length=20, blank=True, null=True)
    comandante = models.CharField(max_length=150, blank=True, null=True)
    ubicacion = models.CharField(
        max_length=150,
        blank=True,
        null=True,
        help_text="Sector/barrio o coordenadas (ej: -29.9530, -71.3380)"
    )

    class Meta:
        verbose_name = "Compañía"
        verbose_name_plural = "Compañías"
        ordering = ["nombre"]
        indexes = [
            models.Index(fields=["nombre"]),
            models.Index(fields=["rut"]),
        ]

    def __str__(self):
        return f"{self.nombre} ({self.rut})" if self.rut else self.nombre
    
    def toJSON(self):
        item = model_to_dict(self)
        return item

class ClavesActos(models.Model):
    clave = models.CharField(
        "Clave",
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Código de la clave (ej.: 10-0-1)."
    )
    significado = models.TextField(
        "Significado",
        help_text="Descripción/definición de la clave."
    )

    class Meta:
        db_table = "claves_actos"
        verbose_name = "Clave de acto"
        verbose_name_plural = "Claves de acto"
        ordering = ["clave"]
        indexes = [
            models.Index(fields=["clave"], name="claves_actos_clave_idx"),
        ]

    def __str__(self):
        resumen = (self.significado[:70] + "…") if len(self.significado) > 70 else self.significado
        return f"{self.clave} — {resumen}"
    
    def toJSON(self):
        item = model_to_dict(self)
        return item


###################################################################################

class InformeServicio(models.Model):

    acto = models.ForeignKey(
        'ClavesActos',
        on_delete=models.SET_NULL,
        null=True,
        related_name='informes_servicio',
        verbose_name="Clave del Acto"
    )
    correlativo = models.IntegerField(null=True)
    fecha_creacion = models.DateTimeField(null=True, blank=True)
    direccion = models.CharField("Dirección",max_length=255, null=True)
    numero = models.CharField(max_length=50, null=True)
    esquina = models.CharField(max_length=150, null=True, blank=True)
    poblacion = models.CharField("Población",max_length=150, null=True, blank=True)
    block = models.CharField(max_length=50, null=True, blank=True)
    depto = models.CharField(max_length=50, null=True, blank=True)
    comuna = models.CharField(max_length=150, null=True)
    sector = models.CharField(max_length=150, null=True)

    #Características del lugar para 2 informes
    lugar_casa = models.BooleanField(default=False, verbose_name="Casa")
    lugar_depart = models.BooleanField(default=False, verbose_name="Departamento")
    lugar_negocio = models.BooleanField(default=False, verbose_name="Negocio")
    lugar_edifpubl = models.BooleanField(default=False, verbose_name="Edificio Público")
    lugar_industria = models.BooleanField(default=False, verbose_name="Industria")
    lugar_sitio_eriazo = models.BooleanField(default=False, verbose_name="Sitio Eriazo")
    lugar_est_educac = models.BooleanField(default=False, verbose_name="Establ. Educacional")
    lugar_via_publica = models.BooleanField(default=False, verbose_name="Vía Pública")
    lugar_otros = models.CharField(max_length=200, null=True, blank=True, verbose_name="Otros")

    observaciones = models.TextField(null=True, blank=True)
    resumen = models.TextField(null=True)
    informe_terminado = models.BooleanField(default=False, verbose_name="Informe terminado")

    def __str__(self):
        return f"Informe {self.id} - {self.acto}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        item = model_to_dict(self)

        # identificar tipo de informe
        if hasattr(self, "informeincendio"):
            item["tipo"] = "Incendio"
            item["informe_id"] = self.informeincendio.id
        elif hasattr(self, "informerescate"):
            item["tipo"] = "Rescate"
            item["informe_id"] = self.informerescate.id
        else:
            item["tipo"] = "Desconocido"
            item["informe_id"] = None

        return item



class InformeRescate(models.Model):
    informe = models.OneToOneField(InformeServicio, on_delete=models.CASCADE)
    cantidad_vehiculos = models.IntegerField("Cantidad de Vehículos",null=True, blank=True)

    def __str__(self):
        return f"Rescate - {self.informe.id}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        item = model_to_dict(self)
        item['informe'] = self.informe.toJSON()
        return item


class InformeIncendio(models.Model):
    informe = models.OneToOneField(InformeServicio, on_delete=models.CASCADE)

    fase_ignicion = models.BooleanField("Ignición", default=False)
    fase_incremento_temp = models.BooleanField("Incremento de Temperatura", default=False)
    fase_libre_combustion = models.BooleanField("Libre Combustión", default=False)
    fase_latente_combustion = models.BooleanField("Latente de Combustión", default=False)
    fase_decaimiento = models.BooleanField("Decaimiento", default=False)

    origen = models.TextField(null=True, blank=True)
    cedula_identidad = models.CharField("Cédula de Identidad", max_length=20, null=True, blank=True)
    condicion_propietario = models.CharField(
        "Ocupado por",
        max_length=50,
        choices=[
            ("Propietario", "Propietario"),
            ("Arrendatario", "Arrendatario"),
            ("Otro", "Otro"),
        ],
        null=True,
        blank=True,
    )
    nombre_ocupante = models.CharField("Nombre Completo", max_length=90, null=True, blank=True)
    grupo_familiar_total = models.PositiveIntegerField("Total Grupo Familiar", null=True, blank=True)
    grupo_familiar_adultos = models.PositiveIntegerField("Adultos", null=True, blank=True)
    grupo_familiar_menores = models.PositiveIntegerField("Menores", null=True, blank=True)
    telefono_contacto = models.CharField("Teléfono", max_length=20, null=True, blank=True)

    def __str__(self):
        return f"Incendio - {self.informe.id}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        item = model_to_dict(self)
        item['informe'] = self.informe.toJSON()
        return item




class VehiculoInvolucrado(models.Model):
    informe_rescate = models.ForeignKey(InformeRescate, on_delete=models.CASCADE, related_name="vehiculos")
    placa_patente = models.CharField("Placa Patente",max_length=50, null=True, blank=True)
    marca = models.CharField(max_length=100, null=True, blank=True)
    modelo = models.CharField(max_length=100, null=True, blank=True)
    cantidad_ocupantes = models.IntegerField(null=True, blank=True)
    dano = models.DecimalField("% Daño",max_digits=5, decimal_places=2, null=True, blank=True)
    inc_origen = models.CharField("Inicio del Incendio", max_length=100, null=True, blank=True)

    def __str__(self):
        return f"{self.placa_patente} - {self.marca}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)

class Conductores(models.Model):
    informe_rescate = models.ForeignKey(InformeRescate, on_delete=models.CASCADE, related_name="conductores")
    nombre = models.CharField(max_length=50, null=True, blank=True)
    rut = models.CharField(max_length=25, null=True, blank=True)


    def __str__(self):
        return f"{self.nombre} - {self.rut}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)

class Lesionado(models.Model):
    informe = models.ForeignKey(InformeServicio, on_delete=models.CASCADE, related_name="lesionados")
    nombre = models.CharField(max_length=150, null=True, blank=True)
    run = models.CharField("RUT",max_length=20, null=True, blank=True)
    sexo = models.CharField(max_length=10, null=True, blank=True)
    edad = models.IntegerField(null=True, blank=True)
    vehiculo = models.CharField(max_length=100, null=True, blank=True)
    fallecido = models.BooleanField(default=False)
    lesionado = models.BooleanField(default=False)


    def __str__(self):
        return self.nombre or "Lesionado"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)


class Afectado(models.Model):
    informe_incendio = models.ForeignKey(InformeIncendio, on_delete=models.CASCADE, related_name="afectados")
    nombre = models.CharField(max_length=150, null=True, blank=True)
    run = models.CharField("RUT",max_length=20, null=True, blank=True)
    tipo = models.CharField(max_length=50, choices=[("propietario","Propietario"),("arrendatario","Arrendatario"),("otro","Otro")], null=True, blank=True)
    direccion = models.CharField(max_length=200, null=True, blank=True)
    adultos = models.IntegerField('Adultos',null=True, blank=True)
    menores = models.IntegerField('Menores',null=True, blank=True)
    danos_vivienda = models.DecimalField("Daños Vivienda",max_digits=5, decimal_places=2, null=True, blank=True)
    danos_enseres = models.DecimalField("Daños Enseres",max_digits=5, decimal_places=2, null=True, blank=True)
    danos_vehiculos = models.DecimalField("Daños Vehículos",max_digits=5, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return self.nombre or "Afectado"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)


class MaterialPeligroso(models.Model):
    TIPO_CHOICES = [
        ('EXPLOSIVOS', 'Explosivos'),
        ('GASES', 'Gases'),
        ('LIQUIDOS', 'Líquidos'),
        ('SOLIDOS', 'Sólidos'),
        ('VENENO', 'Veneno'),
        ('RADIOACTIVOS', 'Radioactivos'),
        ('CORROSIVO', 'Corrosivo'),
        ('OXIDANTES', 'Oxidantes'),
        ('VARIOS', 'Varios'),
        ('NO_CLASIFICADOS', 'No Clasificados'),
    ]

    informe = models.ForeignKey(InformeServicio, on_delete=models.CASCADE, related_name="materiales")
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, null=True, blank=True)
    nombre = models.CharField(max_length=150, null=True, blank=True)
    compania_distribuidora = models.CharField("Compañia Distribuidora", max_length=150, null=True, blank=True)
    cantidad = models.CharField(max_length=50, null=True, blank=True)

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.nombre}" if self.tipo else (self.nombre or "Material Peligroso")

    def toJSON(self):
        from django.forms.models import model_to_dict
        item = model_to_dict(self)
        item['tipo'] = self.get_tipo_display() if self.tipo else None
        return item



class Seguro(models.Model):
    informe = models.ForeignKey(InformeServicio, on_delete=models.CASCADE, related_name="seguros")
    compania = models.CharField("Compañia Aseguradora",max_length=150, null=True, blank=True)
    especies_aseguradas = models.CharField("Especies Aseguradas",max_length=200, null=True, blank=True)

    def __str__(self):
        return self.compania or "Seguro"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)


class Concurrencia(models.Model):
    TIPO_CHOICES = [
        ('AMBULANCIA', 'Ambulancia'),
        ('CARABINEROS', 'Carabineros'),
        ('OFICINA_EMERGENCIA', 'Oficina de Emergencia'),
        ('APOYO_OTROS_CUERPOS', 'Apoyo otros cuerpos'),
        ('OTRO_APOYO', 'Otro apoyo'),
    ]

    informe = models.ForeignKey(InformeServicio, on_delete=models.CASCADE, related_name="concurrencias")
    tipo = models.CharField(max_length=30, choices=TIPO_CHOICES, null=True, blank=True)
    procedencia = models.CharField(max_length=150, null=True, blank=True)
    num_moviles = models.IntegerField(null=True, blank=True, verbose_name="Nº de Móvil")
    a_cargo = models.CharField("A Cargo",max_length=150, null=True, blank=True)

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.procedencia}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        item = model_to_dict(self)
        item['tipo'] = self.get_tipo_display() if self.tipo else None
        return item


class RescateDet(models.Model):
    informe = models.OneToOneField(InformeRescate, on_delete=models.CASCADE, related_name="det")

    investigado_por = models.CharField(max_length=150, null=True, blank=True)
    fecha = models.DateField(null=True, blank=True)
    hora_inicio = models.TimeField(null=True, blank=True)
    hora_final = models.TimeField(null=True, blank=True)
    hora_llegada_primer_carro = models.TimeField(null=True, blank=True)
    a_cargo_de = models.CharField(max_length=150, null=True, blank=True)

    # Causas (puedes poner hasta 2, como en tu formato)
    causa_vehiculo_1 = models.TextField(null=True, blank=True)
    causa_vehiculo_2 = models.TextField(null=True, blank=True)

    # Material de apoyo
    fotografias = models.BooleanField(default=False)
    muestras = models.BooleanField(default=False)
    videos = models.BooleanField(default=False)
    otros = models.BooleanField(default=False)
    especificar = models.CharField(max_length=200, null=True, blank=True)

    def __str__(self):
        return f"DET - {self.informe}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)
    

class Asistencia(models.Model):
    informe = models.ForeignKey(InformeServicio, on_delete=models.CASCADE, related_name="asistencias")
    compania = models.CharField("Compañia",max_length=150, null=True, blank=True)
    unidad = models.CharField(max_length=100, null=True, blank=True)
    hr63 = models.DateTimeField(null=True, blank=True, verbose_name="Hora 6-3")
    hr69 = models.DateTimeField(null=True, blank=True, verbose_name="Hora 6-9")
    hr610 = models.DateTimeField(null=True, blank=True, verbose_name="Hora 6-10")

    def __str__(self):
        return f"Asistencia - {self.compania or 'Sin compañía'}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        item = model_to_dict(self)
        # convertir fechas a string legible
        item['hr63'] = self.hr63.strftime("%Y-%m-%d %H:%M") if self.hr63 else None
        item['hr69'] = self.hr69.strftime("%Y-%m-%d %H:%M") if self.hr69 else None
        item['hr610'] = self.hr610.strftime("%Y-%m-%d %H:%M") if self.hr610 else None
        return item


class OficialACargo(models.Model):
    informe = models.OneToOneField(InformeServicio, on_delete=models.CASCADE, related_name="oficial_a_cargo")
    nombre = models.CharField(max_length=150, null=True)
    grado = models.CharField(max_length=100, null=True)
    compania = models.CharField("Compañia",max_length=150, null=True)

    def __str__(self):
        return f"{self.nombre} - {self.grado}" if self.nombre else "Oficial a Cargo"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)


class Estadistica(models.Model):
    informe = models.OneToOneField(InformeServicio, on_delete=models.CASCADE, related_name="estadistica")
    nombre = models.CharField(max_length=150, null=True)
    grado = models.CharField(max_length=100, null=True)
    compania = models.CharField("Compañia",max_length=150, null=True)

    def __str__(self):
        return f"{self.nombre} - {self.grado}" if self.nombre else "Tomo Estadísticas"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)


class ConstanciaVoluntario(models.Model):
    informe = models.ForeignKey(InformeServicio, on_delete=models.CASCADE, related_name="constancias_voluntarios")
    nombre = models.CharField(max_length=150, null=True, blank=True)
    compania = models.CharField("Compañia",max_length=150, null=True, blank=True)
    numero_registro = models.CharField("N° Registro",max_length=50, null=True, blank=True)

    def __str__(self):
        return f"{self.nombre} - {self.compania}" if self.nombre else "Voluntario Lesionado"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)


class ConstanciaPolicial(models.Model):
    informe = models.OneToOneField(InformeServicio, on_delete=models.CASCADE, related_name="constancia_policial")
    comisaria = models.CharField(max_length=200, null=True, blank=True)
    libro_numero = models.CharField("Libro N°",max_length=50, null=True, blank=True)
    hoja_numero = models.CharField("Hoja N°",max_length=50, null=True, blank=True)
    parrafo = models.TextField("Párrafo",null=True, blank=True)
    constancia_dejada_por = models.CharField("Constancia Dejada Por",max_length=150, null=True, blank=True)
    cargo = models.CharField(max_length=100, null=True, blank=True)
    fecha = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Constancia en {self.comisaria}" if self.comisaria else "Constancia Policial"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)



class TipoConstruccion(models.Model):
    informe = models.OneToOneField(InformeIncendio, on_delete=models.CASCADE, related_name="tipo_construccion")

    pisos = models.PositiveIntegerField("N° de Pisos", null=True, blank=True)
    construccion_hormigon = models.BooleanField("Hormigón", default=False)
    construccion_acero = models.BooleanField("Acero", default=False)
    construccion_albanileria = models.BooleanField("Albañilería (Ladrillo)", default=False)
    construccion_madera = models.BooleanField("Madera", default=False)
    construccion_adobe = models.BooleanField("Adobe", default=False)
    construccion_prefabricada = models.BooleanField("Pre-Fabricada", default=False)
    construccion_mixta = models.BooleanField("Mixta", default=False)
    construccion_otra_detalle = models.CharField("Otra (Especificar)", max_length=200, null=True, blank=True)

    def __str__(self):
        return f"Tipo Construcción - {self.informe}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)
    
    
class LugarInicio(models.Model):
    informe = models.OneToOneField(
        InformeIncendio, on_delete=models.CASCADE, related_name="lugar_inicio")

    pisos = models.IntegerField("N° de Pisos", null=True, blank=True)

    lugar_dormitorio = models.BooleanField("Dormitorio", default=False)
    lugar_living = models.BooleanField("Living", default=False)
    lugar_comedor = models.BooleanField("Comedor", default=False)
    lugar_cocina = models.BooleanField("Cocina", default=False)
    lugar_bano = models.BooleanField("Baño", default=False)
    lugar_bodega = models.BooleanField("Bodega", default=False)
    lugar_otro_detalle = models.CharField("Otro (Especificar)", max_length=200, null=True, blank=True)

    def __str__(self):
        return f"Lugar de Inicio - {self.informe}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)
    
    
    
class VehiculoIncendio(models.Model):
    informe_incendio = models.ForeignKey(InformeIncendio, on_delete=models.CASCADE, related_name="vehiculos")
    placa_patente = models.CharField(max_length=50, null=True, blank=True)
    marca = models.CharField(max_length=100, null=True, blank=True)
    modelo = models.CharField(max_length=100, null=True, blank=True)
    lugar_ini = models.CharField("Lugar de Inicio del Fuego", max_length=100, null=True, blank=True )

    def __str__(self):
        return f"{self.placa_patente} - {self.marca}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)
    
    
    
class DetalleDanos(models.Model):
    informe = models.OneToOneField(InformeIncendio, on_delete=models.CASCADE, related_name="detalle_danos")

    vivienda = models.PositiveIntegerField("Vivienda (%)", null=True, blank=True)
    enseres = models.PositiveIntegerField("Enseres (%)", null=True, blank=True)
    vehiculo = models.PositiveIntegerField("Vehículo (%)", null=True, blank=True)
    otros_danos_detalle = models.TextField("Otros Daños (Detalle)", null=True, blank=True)

    def __str__(self):
        return f"Detalles de Daños - {self.informe}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)
    
    
    
class TipoIncendio(models.Model):
    informe = models.OneToOneField(InformeIncendio, on_delete=models.CASCADE, related_name="tipo_incendio")

    incendio_compartimental = models.BooleanField("Compartimental", default=False)
    incendio_estructural = models.BooleanField("Estructural", default=False)
    incendio_multicompartimental = models.BooleanField("Multicompartimental", default=False)
    observaciones = models.TextField("Observaciones", null=True, blank=True)

    def __str__(self):
        return f"Tipo de Incendio - {self.informe}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)


class IncendioDet(models.Model):
    informe = models.OneToOneField(InformeIncendio, on_delete=models.CASCADE, related_name="det")

    investigado_por = models.CharField(max_length=150, null=True, blank=True)
    fecha = models.DateField(null=True, blank=True)
    hora_inicio = models.TimeField(null=True, blank=True)
    hora_final = models.TimeField(null=True, blank=True)
    hora_llegada_primer_carro = models.TimeField(null=True, blank=True)
    a_cargo_de = models.CharField(max_length=150, null=True, blank=True)

    
    nombre_oficial = models.CharField(null=True, blank=True)
    causa = models.TextField(null=True, blank=True)

    # Material de apoyo
    fotografias = models.BooleanField(default=False)
    muestras = models.BooleanField(default=False)
    videos = models.BooleanField(default=False)
    otros = models.BooleanField(default=False)
    especificar = models.CharField(max_length=200, null=True, blank=True)

    def __str__(self):
        return f"DET - {self.informe}"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)

class GasIncendio(models.Model):
    informe = models.ForeignKey("InformeIncendio", on_delete=models.CASCADE, related_name="gases")

    # Checkboxes de origen
    cilindro = models.BooleanField("Cilindro", default=False)
    estanque = models.BooleanField("Estanque", default=False)
    caneria = models.BooleanField("Cañería", default=False)

    # Campos numéricos asociados
    cantidad_cilindro = models.DecimalField("Cantidad Cilindro (Kgs)", max_digits=6, decimal_places=2, null=True, blank=True)
    cantidad_estanque = models.DecimalField("Cantidad Estanque (Kgs/M3)", max_digits=6, decimal_places=2, null=True, blank=True)
    unidades_cilindro = models.IntegerField(
        "Unidades de Cilindro", null=True, blank=True
    )
    unidades_estanque = models.IntegerField(
        "Unidades de Estanque", null=True, blank=True
    )

    class Meta:
        db_table = "gas_incendio"
        verbose_name = "Gas en Incendio"
        verbose_name_plural = "Gases en Incendio"

    def __str__(self):
        activos = []
        if self.cilindro:
            activos.append(f"Cilindro ({self.cantidad_cilindro or 0} Kgs)")
        if self.estanque:
            activos.append(f"Estanque ({self.cantidad_estanque or 0} Kgs/M3)")
        if self.caneria:
            activos.append("Cañería")
        return " - ".join(activos) if activos else "Gas no especificado"

    def toJSON(self):
        from django.forms.models import model_to_dict
        return model_to_dict(self)