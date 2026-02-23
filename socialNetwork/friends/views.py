from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from .models import FriendRequest
from django.views.decorators.http import require_POST
from notifications.utils import create_notification


@login_required
def send_friend_request(request, username):
    User = get_user_model()
    receiver = get_object_or_404(User, username=username)

    if receiver != request.user:
        friend_request, created = FriendRequest.objects.get_or_create(
            sender=request.user,
            receiver=receiver,
            defaults={'status': 'pending'}
        )

        if created:
            create_notification(
                user=receiver,
                sender=request.user,
                notification_type='friend_request'
            )

    return redirect('profile', username=username)

from .models import Friend


@login_required
def accept_friend_request(request, request_id):
    friend_request = get_object_or_404(FriendRequest, id=request_id)

    if friend_request.receiver == request.user:
        friend_request.status = 'accepted'
        friend_request.save()

        Friend.objects.create(
            user1=friend_request.sender,
            user2=friend_request.receiver
        )
        
        create_notification(
            user=friend_request.sender,
            sender=request.user,
            notification_type='friend_accept'
        )

    return redirect('feed')

@require_POST
@login_required
def accept_friend_request(request, request_id):
    friend_request = get_object_or_404(FriendRequest, id=request_id)

    if friend_request.receiver == request.user:
        friend_request.status = 'accepted'
        friend_request.save()

        Friend.objects.create(
            user1=friend_request.sender,
            user2=friend_request.receiver
        )

    return redirect('profile', username=friend_request.sender.username)