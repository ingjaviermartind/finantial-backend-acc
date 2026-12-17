from rest_framework import serializers
from Backend.models import IndividualQuote, GroupQuoteItem, GroupQuote, QuoteLog
from Backend.serializers import EvaluationResultSerializer


class IndividualQuoteSerializer(serializers.ModelSerializer):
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
    suggested_price = EvaluationResultSerializer(read_only=True)
    floor_price = EvaluationResultSerializer(read_only=True)
    class Meta:
        model = IndividualQuote
        fields = [
            'municipality_name',
            'department_name',
            'subsegment_name',
            'product_name',
            'capacity',
            'sensitivity',
            'price_per_mbps',
            'initial_income',
            'initial_capex',
            'is_direct',
            'suggested_price',
            'floor_price',
        ]


class GroupQuoteItemSerializer(serializers.ModelSerializer):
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
    result = EvaluationResultSerializer(read_only=True)
    class Meta:
        model = GroupQuoteItem
        fields = [
            'id',
            'municipality_name',
            'department_name',
            'subsegment_name',
            'product_name',
            'capacity',
            'sensitivity',
            'price_per_mbps',
            'initial_income',
            'initial_capex',
            'is_direct',
            'result',
        ]


class GroupQuoteSerializer(serializers.ModelSerializer):
    consolidated_result = EvaluationResultSerializer(read_only=True)
    items = GroupQuoteItemSerializer(many=True, read_only=True)

    class Meta:
        model = GroupQuote
        fields = [
            'consolidated_result',
            'items',
        ]


class QuoteSerializer(serializers.ModelSerializer):
    created_by_name = serializers.SerializerMethodField()
    individual = IndividualQuoteSerializer(
        read_only=True,
        allow_null=True
    )
    group = GroupQuoteSerializer(
        read_only=True,
        allow_null=True
    )
    class Meta:
        model = QuoteLog
        fields = [
            'id',
            'code',
            'type',
            'contract_time',
            'created_by_name',
            'created_at',
            'individual',
            'group',
        ]
        read_only_fields = fields
    def get_created_by_name(self, obj):
        user = obj.created_by
        return user.get_full_name() or user.username
#
# EOF
#