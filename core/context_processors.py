from django.conf import settings

def webpush_keys(request):
    return {
        'VAPID_PUBLIC_KEY': settings.WEBPUSH_SETTINGS.get('VAPID_PUBLIC_KEY', '')
    }
