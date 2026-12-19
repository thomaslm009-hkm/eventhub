from django.contrib.auth import get_user_model
from django.db.models import Q, F
from rest_framework import generics

from .models import Category, Event
from .serializers import CategorySerializer, EventSerializer


def _resolve_organizer(user):
    if user and user.is_authenticated:
        return user
    User = get_user_model()
    return User.objects.filter(email='organizer@eventhub.io').first() or User.objects.first()


class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class EventListCreateView(generics.ListCreateAPIView):
    serializer_class = EventSerializer

    def get_queryset(self):
        # Task 3: Optimized queryset resolving N+1 on category, organizer, and attendees
        queryset = Event.objects.active_with_details()

        # Optional query parameter filters for mobile/frontend clients
        category_slug = self.request.query_params.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug.strip())

        max_price = self.request.query_params.get('max_price')
        if max_price is not None:
            queryset = queryset.filter(price__lt=max_price)

        affordable_or_webdev = self.request.query_params.get('affordable_or_webdev')
        if affordable_or_webdev == 'true':
            queryset = queryset.filter(Q(price__lt=50.00) | Q(category__slug='web-dev'))

        over_capacity = self.request.query_params.get('over_capacity')
        if over_capacity == 'true':
            queryset = queryset.filter(registered_attendees__gt=F('max_capacity'))

        return queryset

    def perform_create(self, serializer):
        serializer.save(organizer=_resolve_organizer(self.request.user))


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = (
        Event.objects.select_related('category', 'organizer')
        .prefetch_related('attendees')
        .all()
    )
    serializer_class = EventSerializer
