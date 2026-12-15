from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Todo


@login_required
def home(request):
    all_todo = Todo.objects.filter(author=request.user).order_by("-pk")
    return render(request, "todo/home.html", {"all_todo": all_todo})


@login_required
@require_POST
def addTodo(request):
    content = request.POST.get("content", "").strip()
    if content:
        Todo.objects.create(title="", content=content, author=request.user)
    return redirect("home")


@login_required
@require_POST
def deleteTodo(request, item_id):
    # Only the owner can delete a task.
    todo_item = get_object_or_404(Todo, pk=item_id, author=request.user)
    todo_item.delete()
    return redirect("home")


@login_required
def editTodo(request, item_id):
    todo_item = get_object_or_404(Todo, pk=item_id, author=request.user)
    if request.method == "POST":
        content = request.POST.get("content", "").strip()
        if content:
            todo_item.content = content
            todo_item.save()
        return redirect("home")
    return render(request, "todo/edit.html", {"todo": todo_item})
