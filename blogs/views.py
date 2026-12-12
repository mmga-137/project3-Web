from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import BlogPostForm
from .models import BlogPost


def home(request):
    posts = BlogPost.objects.select_related("owner")
    return render(request, "blogs/home.html", {"posts": posts})


@require_http_methods(["GET", "POST"])
def signup(request):
    if request.user.is_authenticated:
        return redirect("blogs:home")
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "账号已创建，可以开始写博客了。")
        return redirect("blogs:home")
    return render(request, "registration/signup.html", {"form": form})


@login_required
@require_http_methods(["GET", "POST"])
def new_post(request):
    form = BlogPostForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.owner = request.user
        post.save()
        messages.success(request, "文章已发布。")
        return redirect("blogs:home")
    return render(request, "blogs/post_form.html", {"form": form})


@login_required
@require_http_methods(["GET", "POST"])
def edit_post(request, post_id):
    post = get_object_or_404(BlogPost, pk=post_id)
    if post.owner_id != request.user.pk:
        raise PermissionDenied

    form = BlogPostForm(request.POST if request.method == "POST" else None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "修改已保存。")
        return redirect("blogs:home")
    return render(request, "blogs/post_form.html", {"form": form, "post": post})
