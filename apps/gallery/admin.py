from django.contrib import admin
from .models import GalleryImage


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'event', 'uploaded_by', 'is_featured', 'created_at']
    list_filter = ['event', 'is_featured']
    list_editable = ['is_featured']
