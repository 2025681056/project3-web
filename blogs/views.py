"""Function views for the personal blog.

Django.pptx (slides 7, 21, 22, 27, 30, 33) defines the four pages, the
owner check and the GET/POST handling of both forms.
"""
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PostForm
from .models import BlogPost


def home(request):
    posts = BlogPost.objects.order_by('-date_added', '-pk')
    return render(request, 'blogs/home.html', {'posts': posts})


def detail(request, pk):
    post = get_object_or_404(BlogPost, pk=pk)
    return render(request, 'blogs/detail.html', {'post': post})


@login_required
def new_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            return redirect('blogs:detail', pk=post.pk)
    else:
        form = PostForm()
    return render(request, 'blogs/new_post.html', {'form': form})


@login_required
def edit_post(request, pk):
    post = get_object_or_404(BlogPost, pk=pk)
    if post.owner != request.user:
        raise PermissionDenied
    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect('blogs:detail', pk=post.pk)
    else:
        form = PostForm(instance=post)
    return render(request, 'blogs/edit_post.html', {'form': form, 'post': post})
