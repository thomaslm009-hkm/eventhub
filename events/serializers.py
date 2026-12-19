from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Category, Event


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']


class OrganizerSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ['id', 'email', 'username']


class EventSerializer(serializers.ModelSerializer):
    category_detail = CategorySerializer(source='category', read_only=True)
    organizer_detail = OrganizerSerializer(source='organizer', read_only=True)
    attendee_emails = serializers.SlugRelatedField(
        source='attendees',
        many=True,
        read_only=True,
        slug_field='email',
    )

    class Meta:
        model = Event
        fields = [
            'id',
            'title',
            'description',
            'category',
            'category_detail',
            'organizer',
            'organizer_detail',
            'attendee_emails',
            'price',
            'max_capacity',
            'registered_attendees',
            'is_active',
            'event_date',
            'created_at',
        ]
        read_only_fields = ['id', 'organizer', 'created_at']

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

    def validate_max_capacity(self, value):
        if value <= 0:
            raise serializers.ValidationError("max_capacity must be greater than 0.")
        return value
