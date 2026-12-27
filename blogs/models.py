"""The model that describes one blog post.

Django.pptx (reference slide 28) defines BlogPost with title, text,
date_added and owner. One object is one database row.
"""
from django.conf import settings
from django.db import models


class BlogPost(models.Model):
    title = models.CharField(max_length=160)
    text = models.TextField()
    date_added = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )

    class Meta:
        ordering = ['-date_added', '-pk']

    def __str__(self):
        return self.title
