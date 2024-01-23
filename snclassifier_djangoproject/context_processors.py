from django.conf import settings

def global_settings(request):
    return {
        'BUILD_ID': settings.BUILD_ID,
    }