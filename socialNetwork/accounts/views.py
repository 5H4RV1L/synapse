from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from friends.models import FriendRequest, Friend
from posts.models import Post
from django.contrib.auth import get_user_model, login
from django.contrib import messages


@login_required
def profile(request, username):
    User = get_user_model()
    profile_user = get_object_or_404(User, username=username)

    # Check friendship
    is_friend = Friend.objects.filter(
        Q(user1=request.user, user2=profile_user) |
        Q(user1=profile_user, user2=request.user)
    ).exists()
    
    # Determine post visibility
    if request.user == profile_user or is_friend:
        posts = Post.objects.filter(
            author=profile_user,
            is_deleted=False
        ).order_by('-created_at')
    else:
        posts = Post.objects.none()

    # Check friendship
    is_friend = Friend.objects.filter(
        Q(user1=request.user, user2=profile_user) |
        Q(user1=profile_user, user2=request.user)
    ).exists()

    # Check if request already sent
    sent_request = FriendRequest.objects.filter(
        sender=request.user,
        receiver=profile_user,
        status='pending'
    ).first()

    # Check if received request
    received_request = FriendRequest.objects.filter(
        sender=profile_user,
        receiver=request.user,
        status='pending'
    ).first()
    
    friends = []

    if request.user == profile_user:
        friendships = Friend.objects.filter(
            Q(user1=profile_user) | Q(user2=profile_user)
        )
    
        for f in friendships:
            friends.append(
                f.user2 if f.user1 == profile_user else f.user1
            )

    context = {
        'profile_user': profile_user,
        'posts': posts,
        'is_friend': is_friend,
        'sent_request': sent_request,
        'received_request': received_request,
        'friends': friends,
    }

    return render(request, 'accounts/profile.html', context)

@login_required
def search_profile(request):
    username = request.GET.get('username')
    if username:
        return redirect('profile', username=username)
    return redirect('feed')

@login_required
def search_page(request):
    query = request.GET.get('q')
    results = None
    friends = None

    if query:
        from django.contrib.auth import get_user_model
        User = get_user_model()
        results = User.objects.filter(username__icontains=query)
    else:
        from friends.models import Friend
        friendships = Friend.objects.filter(
            Q(user1=request.user) | Q(user2=request.user)
        )
        friends = []
        for f in friendships:
            friends.append(f.user1 if f.user2 == request.user else f.user2)

    return render(request, 'accounts/search.html', {
        'results': results,
        'friends': friends
    })

@login_required
def settings_page(request):
    return render(request, 'accounts/settings.html')


@login_required
def change_theme(request):
    if request.method == 'POST':
        theme = request.POST.get('theme', 'dark')
        # Validate to prevent arbitrary values
        valid_themes = ['dark', 'neo-brutalism', 'joyce']
        if theme in valid_themes:
            request.user.theme_preference = theme
            request.user.save()
    return redirect('profile', username=request.user.username)


@login_required
def toggle_theme(request):
    user = request.user
    if user.theme_preference == 'light':
        user.theme_preference = 'dark'
    else:
        user.theme_preference = 'light'
    user.save()

    return redirect('settings_page')


@login_required
def set_theme(request):
    if request.method == 'POST':
        theme = request.POST.get('theme', 'scifi')
        user = request.user
        user.theme_preference = theme
        user.save()
    
    return redirect('settings_page')


def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        User = get_user_model()

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return redirect('signup')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        login(request, user)
        return redirect('feed')

    return render(request, 'accounts/signup.html')

@login_required
def change_profile_photo(request):
    if request.method == 'POST':
        image = request.FILES.get('profile_photo')

        if image:
            if image.content_type not in ['image/jpeg', 'image/png']:
                return redirect('profile', username=request.user.username)

            if image.size > 5 * 1024 * 1024:
                return redirect('profile', username=request.user.username)

            request.user.profile_photo = image
            request.user.save()

    return redirect('profile', username=request.user.username)