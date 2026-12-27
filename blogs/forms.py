"""ModelForm used by both the new-post and edit-post views.

Django.pptx (reference slide 32): the author supplies title and text only.
The server already knows the author and the post ID.
"""
from django import forms

from .models import BlogPost


class PostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ['title', 'text']
        labels = {'title': 'Title', 'text': 'Text'}
        widgets = {'text': forms.Textarea(attrs={'rows': 10})}
