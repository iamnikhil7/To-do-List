from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class Todo(models.Model):
    LOW, MEDIUM, HIGH = 1, 2, 3
    PRIORITY_CHOICES = [(HIGH, "High"), (MEDIUM, "Medium"), (LOW, "Low")]

    title = models.CharField(max_length=15, blank=True)
    content = models.TextField(default="")
    date_posted = models.DateTimeField(default=timezone.now)
    author = models.ForeignKey(User, on_delete=models.CASCADE)

    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    priority = models.PositiveSmallIntegerField(choices=PRIORITY_CHOICES, default=MEDIUM)
    due_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["completed", "-pk"]

    def __str__(self):
        return self.content[:40]

    def set_completed(self, done):
        self.completed = done
        self.completed_at = timezone.now() if done else None

    @property
    def is_overdue(self):
        return bool(self.due_date and not self.completed and self.due_date < timezone.localdate())

    @property
    def is_due_today(self):
        return bool(self.due_date and not self.completed and self.due_date == timezone.localdate())
