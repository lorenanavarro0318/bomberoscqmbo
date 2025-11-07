# IMPORTAMOS EL SISTEMA OPERATIVO PARA INTERACTUAR CON RUTAS DE ARCHIVOS
import os

# DEFINIMOS LA RUTA BASE DEL PROYECTO, SUBIENDO DOS NIVELES DESDE ESTE ARCHIVO
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# CONFIGURACIÓN DE BASE DE DATOS POSTGRESQL (IDEAL PARA PRODUCCIÓN O ESCALABILIDAD)
POSTGRESQL = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2',  # Motor para PostgreSQL
        'NAME': 'bombero',        # Nombre de la base de datos
        'USER': 'admin',        # Usuario para conectarse
        'PASSWORD': '123',    # Contraseña del usuario
        'HOST': 'localhost',        # Dirección del servidor (localhost, IP, etc.)
        'PORT': '5432',        # Puerto del servidor (por defecto: 5432)
    }
}