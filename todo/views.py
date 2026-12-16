from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Todo

FILTERS = {"all", "active", "done"}
SORTS = {
    "new": ["completed", "-pk"],
    "due": None,  # handled separately so tasks without a date go last
    "priority": ["completed", "-priority", "-pk"],
}


def _read_task_fields(post):
    """Pull content, priority and due date out of a form. Bad values fall back to defaults."""
    content = post.get("content", "").strip()
    try:
        priority = int(post.get("priority", Todo.MEDIUM))
    except ValueError:
        priority = Todo.MEDIUM
    if priority not in (Todo.LOW, Todo.MEDIUM, Todo.HIGH):
        priority = Todo.MEDIUM
    due = post.get("due_date") or None
    if due:
        try:
            due = date.fromisoformat(due)
        except ValueError:
            due = None
    return content, priority, due


def _back_to_list(request):
    # Keep the filter, search and sort the user had when they acted.
    query = request.POST.get("next_query", "")
    return redirect(f"/?{query}" if query else "home")


@login_required
def home(request):
    show = request.GET.get("show", "all")
    show = show if show in FILTERS else "all"
    sort = request.GET.get("sort", "new")
    sort = sort if sort in SORTS else "new"
    search = request.GET.get("q", "").strip()

    mine = Todo.objects.filter(author=request.user)
    tasks = mine
    if show == "active":
        tasks = tasks.filter(completed=False)
    elif show == "done":
        tasks = tasks.filter(completed=True)
    if search:
        tasks = tasks.filter(Q(content__icontains=search) | Q(title__icontains=search))

    if sort == "due":
        # Tasks with no due date go to the bottom, not the top.
        tasks = tasks.order_by("completed", F("due_date").asc(nulls_last=True), "-priority")
    else:
        tasks = tasks.order_by(*SORTS[sort])

    total = mine.count()
    done = mine.filter(completed=True).count()
    today = timezone.localdate()
    context = {
        "all_todo": tasks,
        "show": show,
        "sort": sort,
        "search": search,
        "total": total,
        "done": done,
        "active": total - done,
        "overdue": mine.filter(completed=False, due_date__lt=today).count(),
        "percent": round(100 * done / total) if total else 0,
        "priorities": Todo.PRIORITY_CHOICES,
        "today": today,
        "query": request.GET.urlencode(),
    }
    return render(request, "todo/home.html", context)


@login_required
@require_POST
def addTodo(request):
    content, priority, due = _read_task_fields(request.POST)
    if content:
        Todo.objects.create(title="", content=content, priority=priority, due_date=due, author=request.user)
    else:
        messages.warning(request, "Type something before adding a task.")
    return _back_to_list(request)


@login_required
@require_POST
def toggleTodo(request, item_id):
    todo_item = get_object_or_404(Todo, pk=item_id, author=request.user)
    todo_item.set_completed(not todo_item.completed)
    todo_item.save()
    return _back_to_list(request)


@login_required
@require_POST
def deleteTodo(request, item_id):
    # Only the owner can delete a task.
    todo_item = get_object_or_404(Todo, pk=item_id, author=request.user)
    todo_item.delete()
    return _back_to_list(request)


@login_required
@require_POST
def clearCompleted(request):
    count, _ = Todo.objects.filter(author=request.user, completed=True).delete()
    if count:
        messages.success(request, f"Cleared {count} finished task{'s' if count != 1 else ''}.")
    return _back_to_list(request)


@login_required
def editTodo(request, item_id):
    todo_item = get_object_or_404(Todo, pk=item_id, author=request.user)
    if request.method == "POST":
        content, priority, due = _read_task_fields(request.POST)
        if content:
            todo_item.content = content
            todo_item.priority = priority
            todo_item.due_date = due
            todo_item.save()
        return redirect("home")
    return render(request, "todo/edit.html", {"todo": todo_item, "priorities": Todo.PRIORITY_CHOICES})
