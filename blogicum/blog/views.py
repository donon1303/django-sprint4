from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timezone import now

from core.constants import POSTS_BY_PAGE
from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post, User


def posts(owner=None):
    visible = Q(is_published=True, pub_date__lte=now(),
                category__is_published=True)
    if owner and owner.is_authenticated:
        visible |= Q(author=owner)
    return Post.objects.filter(visible).select_related(
        'author', 'location', 'category'
    )


def page(request, queryset):
    items = queryset.annotate(comment_count=Count('comments')).order_by(
        '-pub_date', '-pk'
    )
    return Paginator(items, POSTS_BY_PAGE).get_page(request.GET.get('page'))


def index(request):
    context = {'page_obj': page(request, posts())}
    return render(request, 'blog/index.html', context)


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    return render(request, 'blog/category.html', {
        'category': category,
        'page_obj': page(request, posts().filter(category=category)),
    })


def profile(request, username):
    user = get_object_or_404(User, username=username)
    return render(request, 'blog/profile.html', {
        'profile': user,
        'page_obj': page(request, posts(request.user).filter(author=user)),
    })


@login_required
def edit_profile(request):
    data = request.POST if request.method == 'POST' else None
    form = ProfileForm(data, instance=request.user)
    if form.is_valid():
        return redirect('blog:profile', form.save().username)
    return render(request, 'blog/user.html', {'form': form})


def post_detail(request, post_id):
    post = get_object_or_404(posts(request.user), pk=post_id)
    return render(request, 'blog/detail.html', {
        'post': post, 'form': CommentForm(),
        'comments': post.comments.select_related('author'),
    })


@login_required
def post_form(request, post_id=None, delete=False):
    post = None
    if post_id is not None:
        post = get_object_or_404(Post, pk=post_id)
        if post.author_id != request.user.pk:
            return redirect('blog:post_detail', post_id)
    data = request.POST if request.method == 'POST' else None
    form = PostForm(data, request.FILES or None, instance=post)
    if request.method == 'POST':
        if delete:
            post.delete()
            return redirect('blog:index')
        if form.is_valid():
            form.instance.author = request.user
            saved = form.save()
            if post_id:
                return redirect('blog:post_detail', saved.pk)
            return redirect('blog:profile', request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(posts(request.user), pk=post_id)
    data = request.POST if request.method == 'POST' else None
    form = CommentForm(data)
    if form.is_valid():
        form.instance.post = post
        form.instance.author = request.user
        form.save()
    return redirect('blog:post_detail', post_id)


@login_required
def comment_form(request, post_id, comment_id, delete=False):
    comment = get_object_or_404(Comment, post_id=post_id, pk=comment_id)
    if comment.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id)
    if delete and request.method != 'POST':
        return render(request, 'blog/comment.html', {'comment': comment})
    data = request.POST if request.method == 'POST' else None
    form = CommentForm(data, instance=comment)
    if request.method == 'POST':
        if delete:
            comment.delete()
        elif form.is_valid():
            form.save()
        else:
            return render(request, 'blog/comment.html',
                          {'comment': comment, 'form': form})
        return redirect('blog:post_detail', post_id)
    return render(request, 'blog/comment.html',
                  {'comment': comment, 'form': form})
