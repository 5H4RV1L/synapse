from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid
from django.conf import settings
from PIL import Image
from io import BytesIO
from django.core.files.base import ContentFile

class User(AbstractUser):
    
    profile_photo = models.ImageField(
        upload_to='profile_photos/',
        null=True,
        blank=True
    )
    
    THEME_CHOICES = (
        ('dark', 'Cyberpunk Dark'),
        ('neo-brutalism', 'Neo Brutalism'),
        ('joyce', 'Joyce'),
    )

    theme_preference = models.CharField(
        max_length=20,
        choices=THEME_CHOICES,
        default='dark'
    )

    def __str__(self):
        return self.username
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        if self.profile_photo:
            img = Image.open(self.profile_photo.path)

            # Convert PNG with transparency to RGB (JPEG doesn't support alpha)
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            # Resize (max 300x300)
            img.thumbnail((300, 300))

            # Compress and overwrite
            img.save(self.profile_photo.path, format='JPEG', quality=70)

class InviteCode(models.Model):
    code = models.CharField(max_length=50, unique=True, editable=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_invites'
    )
    used_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='used_invite'
    )
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    used_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = uuid.uuid4().hex[:12]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.code