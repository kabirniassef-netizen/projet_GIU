from django.conf import settings


def chatbot(request):
    """Expose la configuration de la bulle Typebot (instance auto-hébergée) aux templates."""
    return {
        'typebot_config': {
            'typebot': settings.TYPEBOT_ID or '',
            'apiHost': settings.TYPEBOT_API_HOST or '',
        },
    }
