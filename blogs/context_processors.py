"""Expose the author introduction to every template."""
from django.conf import settings


def blog_profile(request):
    return {
        'blog_author_name': settings.BLOG_AUTHOR_NAME,
        'blog_author_bio': settings.BLOG_AUTHOR_BIO,
    }
