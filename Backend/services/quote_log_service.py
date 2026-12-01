from Backend import models
from Backend.dtos import PricingRecommendation
from django.db import transaction


class QuoteLogService:

    @staticmethod
    def _save_evaluation(result_dto):
        evaluation = models.EvaluationResult.from_dto(result_dto)
        evaluation.save()
        if result_dto.financial_cashflow is None:
            raise ValueError(
                "La evaluación no contiene información del flujo de caja."
            )
        financial_cashflow = models.FinancialCashFlow.from_dto(
            evaluation=evaluation,
            dto=result_dto.financial_cashflow
        )

        financial_cashflow.save()

        return evaluation

    @staticmethod
    def _generate_code():
        sequence = (
            models.QuoteSequence.objects
            .select_for_update()
            .get(prefix='COI')
        )

        sequence.last_number += 1
        sequence.save(update_fields=['last_number'])

        return f'COI-{sequence.last_number:04d}'

    @staticmethod
    @transaction.atomic
    def create(
        result: PricingRecommendation,
        municipality,
        product,
        subsegment,
        project,
        user
    ):
        suggested = QuoteLogService._save_evaluation(result.suggested)
        floor = QuoteLogService._save_evaluation(result.floor)

        code = QuoteLogService._generate_code()

        quote = models.QuoteLog.objects.create(
            code=code,
            municipality=municipality,
            product=product,
            subsegment=subsegment,
            capacity=project.capacity_mbps,
            contract_time=project.contract_time,
            created_by=user,
            suggested_price=suggested,
            floor_price=floor
        )

        return quote