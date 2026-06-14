import uuid
import os
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator


def inventory_image_path(instance, filename):
    """
    Generate a random UUID filename to prevent path traversal,
    filename collisions, and information disclosure (OWASP File Upload Security).
    """
    ext = filename.split('.')[-1].lower()
    new_filename = f"{uuid.uuid4().hex}.{ext}"
    return os.path.join('inventory_images', new_filename)


# 1. Role-Based Access Control (RBAC) Table
class UserProfile(models.Model):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('normal', 'Normal User'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='normal')

    def __str__(self):
        return f"{self.user.username} - {self.role}"


# 2. Inventory Management Module
class InventoryItem(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    quantity = models.PositiveIntegerField(default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # File Upload Security: validated extension, random UUID filename, stored under MEDIA_ROOT
    image = models.ImageField(
        upload_to=inventory_image_path,
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])]
    )

    def __str__(self):
        return self.name