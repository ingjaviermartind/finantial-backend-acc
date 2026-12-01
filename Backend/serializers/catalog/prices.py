from rest_framework import serializers
from Backend.models import FinancialCashFlow, EvaluationResult

class FinancialCashFlowSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinancialCashFlow
        fields = [
            'id',
            'project_snapshot',
            'variables_snapshot',
            'periods',
            'created_at',
        ]
        read_only_fields = fields


class EvaluationResultSerializer(serializers.ModelSerializer):
    financial_cashflow = serializers.SerializerMethodField()
    class Meta:
        model = EvaluationResult
        fields = [
            'id',
            'approved',
            'capex',
            'opex_m',
            'monthly_income',
            'vpn',
            'tir',
            'payback',
            'payback_percent',
            'margin',
            'financial_cashflow',
        ]
        read_only_fields = fields

    def get_financial_cashflow(self, obj):
        try:
            cashflow = obj.financial_cashflow
        except FinancialCashFlow.DoesNotExist:
            return None

        return FinancialCashFlowSerializer(cashflow).data