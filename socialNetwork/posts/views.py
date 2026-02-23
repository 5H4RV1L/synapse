from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from notifications.utils import create_notification
from .models import Post
from django.shortcuts import get_object_or_404
from .models import Vote
from friends.models import Friend
from django.db import models


@login_required
def feed(request):
    user = request.user

    # Get friendships where user is involved
    friendships = Friend.objects.filter(
        models.Q(user1=user) | models.Q(user2=user)
    )

    # Extract friend IDs
    friend_ids = []
    for f in friendships:
        if f.user1 == user:
            friend_ids.append(f.user2.id)
        else:
            friend_ids.append(f.user1.id)

    # Include user's own posts
    friend_ids.append(user.id)

    posts = Post.objects.filter(
        author__id__in=friend_ids,
        is_deleted=False
    ).order_by('-created_at')

    return render(request, 'posts/feed.html', {'posts': posts})

@login_required
def vote_post(request, post_id, vote_type):
    post = get_object_or_404(Post, id=post_id)

    vote_value = 1 if vote_type == 'up' else -1

    existing_vote = Vote.objects.filter(user=request.user, post=post).first()

    if existing_vote:
        if existing_vote.vote_type == vote_value:
            # Same vote → remove it (toggle off)
            existing_vote.delete()
        else:
            # Change vote
            existing_vote.vote_type = vote_value
            existing_vote.save()
    else:
        # Create new vote
        Vote.objects.create(user=request.user, post=post, vote_type=vote_value)
        
        if post.author != request.user:
            create_notification(
                user=post.author,
                sender=request.user,
                notification_type='upvote' if vote_value == 1 else 'downvote',
                post=post
            )

    return redirect('feed')

@login_required
def create_post_page(request):
    parent_id = request.GET.get('reply_to')

    parent_post = None
    if parent_id:
        parent_post = get_object_or_404(Post, id=parent_id)

    if request.method == 'POST':
        content = request.POST.get('content')
        image = request.FILES.get('image')

        # Create the post
        new_post = Post.objects.create(
            author=request.user,
            content=content,
            image=image,
            parent=parent_post
        )

        # 🔔 Notify friends about new post
        friendships = Friend.objects.filter(
            models.Q(user1=request.user) | models.Q(user2=request.user)
        )

        for f in friendships:
            friend = f.user2 if f.user1 == request.user else f.user1

            create_notification(
                user=friend,
                sender=request.user,
                notification_type='new_post',
                post=new_post
            )

        # 🔔 Notify original author if this is a reply
        if parent_post and parent_post.author != request.user:
            create_notification(
                user=parent_post.author,
                sender=request.user,
                notification_type='reply',
                post=new_post
            )

        return redirect('feed')

    return render(request, 'posts/create_post.html', {
        'parent_post': parent_post
    })


