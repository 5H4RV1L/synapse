from pyexpat.errors import messages

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import GlobalMessage
from django.http import JsonResponse
from django.utils import timezone


@login_required
def chat_page(request):
    return render(request, "chat/chat.html")


@login_required
def get_messages(request):
    messages = GlobalMessage.objects.all().order_by('-created_at')[:30]
    data = [
        {
            "user": msg.user.username,
            "content": msg.content,
            "time": timezone.localtime(msg.created_at).strftime("%H:%M")
        }
        for msg in reversed(messages)
    ]
    return JsonResponse({"messages": data})


@login_required
def send_message(request):
    if request.method == "POST":
        content = request.POST.get("content")

        if content:
            # Create new message
            GlobalMessage.objects.create(
                user=request.user,
                content=content
            )

            # Enforce max 50 messages in database
            messages = GlobalMessage.objects.order_by('-created_at')
            GlobalMessage.objects.exclude(
                id__in=messages[:30].values_list('id', flat=True)
            ).delete()

    return JsonResponse({"status": "ok"})