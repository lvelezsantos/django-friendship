from django.apps import AppConfig


class FriendshipConfig(AppConfig):
    name = 'friendship'
    # Las tablas existentes usan AutoField: no depender del DEFAULT_AUTO_FIELD del proyecto.
    default_auto_field = 'django.db.models.AutoField'
