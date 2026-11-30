from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render

from .models import UserSettings


@login_required
def settings_view(request):
    settings_obj, _ = UserSettings.objects.get_or_create(
        user=request.user, defaults={'dark_mode': False}
    )

    if request.method == 'POST':
        settings_obj.dark_mode = request.POST.get('dark_mode') == 'true'
        settings_obj.save(update_fields=['dark_mode'])
        return JsonResponse({'dark_mode': settings_obj.dark_mode})

    return render(request, 'user_settings/settings.html', {'settings': settings_obj})