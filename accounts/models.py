from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Custom user model; extend later if needed."""

    # Example extra fields (commented for now)
    # phone = models.CharField(max_length=20, blank=True)
    pass
