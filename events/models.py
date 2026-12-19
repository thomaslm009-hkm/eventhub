from django.conf import settings
from django.db import models
from django.db.models import Q, F


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.slug})"


class EventManager(models.Manager):
    """Custom manager encapsulating optimized queries and business lookups."""

    def active_with_details(self):
        """Task 3.1: Resolve N+1 query bottleneck for category, organizer, and attendees."""
        return (
            self.get_queryset()
            .filter(is_active=True)
            .select_related('category', 'organizer')
            .prefetch_related('attendees')
        )

    def affordable_or_webdev(self):
        """Task 3.2 (Q): Retrieve events with price < $50.00 OR category slug == 'web-dev'."""
        return self.active_with_details().filter(
            Q(price__lt=50.00) | Q(category__slug='web-dev')
        )

    def over_capacity(self):
        """Task 3.3 (F): Filter events where registered_attendees exceed max_capacity."""
        return self.active_with_details().filter(
            registered_attendees__gt=F('max_capacity')
        )


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='events',
    )
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='organized_events',
    )
    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='attending_events',
    )
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    max_capacity = models.PositiveIntegerField(default=100)
    registered_attendees = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)
    event_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    objects = EventManager()

    class Meta:
        ordering = ['event_date', 'title']

    def __str__(self):
        return f"{self.title} ({self.category.slug})"
