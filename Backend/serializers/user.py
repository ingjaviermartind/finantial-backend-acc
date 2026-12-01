from django.contrib.auth.models import User
from rest_framework import serializers


class QuoteUserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    area = serializers.CharField(
        source='profile.area.name',
        read_only=True
    )
    area_key = serializers.CharField(
        source='profile.area.key',
        read_only=True
    )
    cargo = serializers.CharField(
        source='profile.cargo',
        read_only=True
    )

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'first_name',
            'last_name',
            'full_name',
            'email',
            'area',
            'area_key',
            'cargo',
        ]

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.username