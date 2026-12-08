"""
Django AppConfig for django_uds.
"""
try:
    from django.apps import AppConfig

    class DjangoUDSConfig(AppConfig):
        name = "django_uds"
        verbose_name = "UDS Partner Integration"

        def ready(self):
            # Ready hook for signals and checks
            pass
except ImportError:
    class DjangoUDSConfig:
        pass
