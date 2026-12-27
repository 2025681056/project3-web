"""Register BlogPost so the two starting posts can be added in the admin site."""
from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'date_added', 'owner')
    list_filter = ('owner',)
    search_fields = ('title', 'text')
