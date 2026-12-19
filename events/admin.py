from django.contrib import admin
from .models import Category, Event


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'category',
        'organizer',
        'price',
        'registered_attendees',
        'max_capacity',
        'is_active',
        'event_date',
    )
    list_filter = ('is_active', 'category', 'event_date')
    search_fields = ('title', 'category__name', 'organizer__email')
