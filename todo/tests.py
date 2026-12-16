from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Todo


class TodoTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("nikhil", password="test-pass-123")
        self.other = User.objects.create_user("someone", password="test-pass-123")
        self.client.login(username="nikhil", password="test-pass-123")

    def task(self, content="Read a paper", user=None, **kwargs):
        return Todo.objects.create(content=content, author=user or self.user, **kwargs)


class AuthTests(TodoTestCase):
    def test_home_needs_login(self):
        self.client.logout()
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_only_my_tasks_are_listed(self):
        self.task("mine")
        self.task("not mine", user=self.other)
        response = self.client.get(reverse("home"))
        self.assertContains(response, "mine")
        self.assertNotContains(response, "not mine")

    def test_cannot_touch_someone_elses_task(self):
        theirs = self.task("theirs", user=self.other)
        for name in ("toggleTodo", "deleteTodo"):
            response = self.client.post(reverse(name, args=[theirs.id]))
            self.assertEqual(response.status_code, 404)
        self.assertEqual(self.client.get(reverse("editTodo", args=[theirs.id])).status_code, 404)
        self.assertTrue(Todo.objects.filter(pk=theirs.pk).exists())


class AddTests(TodoTestCase):
    def test_add_with_priority_and_due_date(self):
        due = timezone.localdate() + timedelta(days=3)
        self.client.post(reverse("addTodo"), {"content": "Submit draft", "priority": "3", "due_date": due.isoformat()})
        t = Todo.objects.get()
        self.assertEqual(t.content, "Submit draft")
        self.assertEqual(t.priority, Todo.HIGH)
        self.assertEqual(t.due_date, due)
        self.assertFalse(t.completed)

    def test_blank_task_is_ignored(self):
        self.client.post(reverse("addTodo"), {"content": "   "})
        self.assertEqual(Todo.objects.count(), 0)

    def test_bad_priority_and_date_fall_back(self):
        self.client.post(reverse("addTodo"), {"content": "x", "priority": "99", "due_date": "not-a-date"})
        t = Todo.objects.get()
        self.assertEqual(t.priority, Todo.MEDIUM)
        self.assertIsNone(t.due_date)

    def test_add_needs_post(self):
        self.assertEqual(self.client.get(reverse("addTodo")).status_code, 405)


class CompleteTests(TodoTestCase):
    def test_toggle_marks_done_and_back(self):
        t = self.task()
        self.client.post(reverse("toggleTodo", args=[t.id]))
        t.refresh_from_db()
        self.assertTrue(t.completed)
        self.assertIsNotNone(t.completed_at)
        self.client.post(reverse("toggleTodo", args=[t.id]))
        t.refresh_from_db()
        self.assertFalse(t.completed)
        self.assertIsNone(t.completed_at)

    def test_clear_completed_only_clears_mine(self):
        self.task("done", completed=True)
        self.task("open")
        self.task("their done", user=self.other, completed=True)
        self.client.post(reverse("clearCompleted"))
        self.assertEqual(list(Todo.objects.filter(author=self.user).values_list("content", flat=True)), ["open"])
        self.assertTrue(Todo.objects.filter(content="their done").exists())


class ListTests(TodoTestCase):
    def test_filters(self):
        self.task("open one")
        self.task("finished one", completed=True)
        active = self.client.get(reverse("home"), {"show": "active"})
        self.assertContains(active, "open one")
        self.assertNotContains(active, "finished one")
        done = self.client.get(reverse("home"), {"show": "done"})
        self.assertContains(done, "finished one")
        self.assertNotContains(done, "open one")

    def test_search(self):
        self.task("Email the advisor")
        self.task("Buy groceries")
        response = self.client.get(reverse("home"), {"q": "advisor"})
        self.assertContains(response, "Email the advisor")
        self.assertNotContains(response, "Buy groceries")

    def test_sort_by_due_date_puts_undated_last(self):
        today = timezone.localdate()
        self.task("no date")
        self.task("later", due_date=today + timedelta(days=5))
        self.task("soon", due_date=today + timedelta(days=1))
        response = self.client.get(reverse("home"), {"sort": "due"})
        order = [t.content for t in response.context["all_todo"]]
        self.assertEqual(order, ["soon", "later", "no date"])

    def test_sort_by_priority(self):
        self.task("low", priority=Todo.LOW)
        self.task("high", priority=Todo.HIGH)
        response = self.client.get(reverse("home"), {"sort": "priority"})
        self.assertEqual(response.context["all_todo"][0].content, "high")

    def test_progress_and_overdue_counts(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        self.task("late", due_date=yesterday)
        self.task("done", completed=True)
        response = self.client.get(reverse("home"))
        self.assertEqual(response.context["percent"], 50)
        self.assertEqual(response.context["overdue"], 1)
        self.assertContains(response, "1 overdue")

    def test_overdue_flags(self):
        today = timezone.localdate()
        self.assertTrue(self.task(due_date=today - timedelta(days=1)).is_overdue)
        self.assertTrue(self.task(due_date=today).is_due_today)
        self.assertFalse(self.task(due_date=today - timedelta(days=1), completed=True).is_overdue)


class EditTests(TodoTestCase):
    def test_edit_updates_everything(self):
        t = self.task("old")
        self.client.post(reverse("editTodo", args=[t.id]), {"content": "new", "priority": "1", "due_date": ""})
        t.refresh_from_db()
        self.assertEqual((t.content, t.priority, t.due_date), ("new", Todo.LOW, None))
