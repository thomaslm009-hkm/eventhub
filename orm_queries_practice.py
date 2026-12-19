"""
Task 3: ORM Performance Tuning & Complex Queries Practice Script
Run with: python orm_queries_practice.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

import django.db
from django.db.models import Q, F
from events.models import Event

print("=== 1. N+1 Query Comparison ===")
django.db.reset_queries()
for ev in Event.objects.filter(is_active=True):
    _ = ev.category.name
    _ = ev.organizer.email
    _ = [u.email for u in ev.attendees.all()]
print(f"Unoptimized queries: {len(django.db.connection.queries)}")

django.db.reset_queries()
for ev in Event.objects.active_with_details():
    _ = ev.category.name
    _ = ev.organizer.email
    _ = [u.email for u in ev.attendees.all()]
print(f"Optimized (select_related + prefetch_related) queries: {len(django.db.connection.queries)}")

print("\n=== 2. Q Object Query: price < $50.00 OR category__slug == 'web-dev' ===")
q_events = Event.objects.filter(Q(price__lt=50.00) | Q(category__slug='web-dev'))
for ev in q_events:
    print(f"  - {ev.title} | ${ev.price} | {ev.category.slug}")

print("\n=== 3. F Expression Query: registered_attendees > max_capacity ===")
f_events = Event.objects.filter(registered_attendees__gt=F('max_capacity'))
for ev in f_events:
    print(f"  - {ev.title} | Registered: {ev.registered_attendees} > Max: {ev.max_capacity}")
