from django.db import models

# Create your models here.

from django.core.validators import MaxLengthValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy

from courses.models import Enrollment, Lesson

User = settings.AUTH_USER_MODEL


# progress tracking 

class LessonProgress(models.Model):
    """Per-lesson progress for one enrollment (completion, time spent, resume position)."""
    
    enrollment = models.ForeignKey(
        Enrollment, on_delete=models.CASCADE, related_name="lesson_progress"
    )
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="progress_records")

    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    time_spent_seconds = models.PositiveIntegerField(default=0)
    last_position_seconds = models.PositiveIntegerField(
        default=0, help_text="Video resume position."
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        unique_together = [("enrollment", "lesson")]
        verbose_name_plural = "Lesson progress"

    def save(self, *args, **kwargs):
        if self.is_completed and self.completed_at is None:
            self.completed_at = timezone.now()
        elif not self.is_completed:
            self.completed_at = None
        super().save(*args, **kwargs)
        recalculate_enrollment_progress(self.enrollment)

    def __str__(self):
        state = "done" if self.is_completed else "in progress"
        return f"{self.enrollment.student.email} / {self.lesson.title} ({state})"