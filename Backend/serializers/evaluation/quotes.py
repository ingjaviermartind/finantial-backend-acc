from rest_framework import serializers
from Backend.models import QuoteLog
from Backend.serializers import EvaluationResultSerializer

class QuoteSerializer(serializers.ModelSerializer):
    # municipality_id = serializers.UUIDField(read_only=True)

    municipality_name = serializers.CharField(
        source='municipality.name',
        read_only=True
    )

    department_name = serializers.CharField(
        source='municipality.department.name',
        read_only=True
    )

    subsegment_name = serializers.CharField(
        source='subsegment.name',
        read_only=True
    )

    product_name = serializers.CharField(
        source='product.name',
        read_only=True
    )

    created_by_name = serializers.SerializerMethodField()

    suggested_price = EvaluationResultSerializer(read_only=True)
    floor_price = EvaluationResultSerializer(read_only=True)

    class Meta:
        model = QuoteLog
        fields = [
            'id',
            'code',
            'municipality_name',
            'department_name',
            'subsegment_name',
            'product_name',
            'capacity',
            'contract_time',
            'created_by_name',
            'created_at',
            'suggested_price',
            'floor_price',
        ]
        read_only_fields = fields

    def get_created_by_name(self, obj):
        user = obj.created_by
        return user.get_full_name() or user.username
