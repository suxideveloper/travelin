from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Custom user model with role-based access."""

    class Role(models.TextChoices):
        USER = 'user', 'User'
        AGENCY = 'agency', 'Agency'
        ADMIN = 'admin', 'Admin'

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.USER,
    )
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def is_agency(self):
        return self.role == self.Role.AGENCY

    @property
    def is_admin_user(self):
        return self.role == self.Role.ADMIN
