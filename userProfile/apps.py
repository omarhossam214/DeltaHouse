from django.apps import AppConfig

class UserprofileConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'userProfile'

    def ready(self):
        import userProfile.signals  # Make sure signals.py exists in this app
