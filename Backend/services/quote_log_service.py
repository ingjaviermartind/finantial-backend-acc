from Backend import models
from Backend.dtos import PricingRecommendation
from django.db import transaction


class QuoteLogService:

    @staticmethod
    def _save_evaluation(result_dto):
        if result_dto.financial_cashflow is None:
            raise ValueError(
                "La evaluación no contiene información del flujo de caja."
            )
        evaluation = models.EvaluationResult.from_dto(result_dto)
        evaluation.save()
        financial_cashflow = models.FinancialCashFlow.from_dto(
            evaluation=evaluation,
            dto=result_dto.financial_cashflow
        )
        financial_cashflow.save()
        return evaluation

    @staticmethod
    def _generate_code(prefix : str):
        sequence = (
            models.QuoteSequence.objects
            .select_for_update()
            .get(prefix=prefix)
        )

        sequence.last_number += 1
        sequence.save(update_fields=['last_number'])

        return f'{prefix}-{sequence.last_number:04d}'

    @staticmethod
    def _create_quote_log(contract_time, user, quote_type):
        prefix = 'COI' if quote_type == 'INDIVIDUAL' else 'COG'
        return models.QuoteLog.objects.create(
            code=QuoteLogService._generate_code(prefix),
            type=quote_type,
            contract_time=contract_time,
            created_by=user
        )

    @staticmethod
    @transaction.atomic
    def create_individual(
        result: PricingRecommendation,
        municipality,
        product,
        subsegment,
        project,
        user
    ):
        suggested = QuoteLogService._save_evaluation(result.suggested)
        floor = QuoteLogService._save_evaluation(result.floor)
        quote = QuoteLogService._create_quote_log(
            contract_time=project.contract_time,
            user=user,
            quote_type='INDIVIDUAL'
        )
        models.IndividualQuote.objects.create(
            quote=quote,
            municipality=municipality,
            product=product,
            subsegment=subsegment,
            capacity=project.capacity_mbps,
            suggested_price=suggested,
            floor_price=floor
        )
        return quote

    
    @staticmethod
    @transaction.atomic
    def create_group(
        result,
        project,
        user
    ):
        # 1. Guardar evaluación consolidada
        consolidated = QuoteLogService._save_evaluation(result)
        # 2. Crear registro principal
        quote = QuoteLogService._create_quote_log(
            contract_time=project.contract_time,
            user=user,
            quote_type='GROUP'
        )
        # 3. Crear detalle grupal
        group = models.GroupQuote.objects.create(
            quote=quote,
            consolidated_result=consolidated
        )
        # 4. Guardar evaluaciones individuales y sus productos
        items = []
        if len(project.products) != len(result.products):
            raise ValueError(
                "La cantidad de productos del proyecto no coincide "
                "con la cantidad de resultados de la evaluación."
            )
        for product, product_result in zip(
            project.products,
            result.products
        ):
            evaluation = QuoteLogService._save_evaluation(
                product_result
            )
            items.append(
                models.GroupQuoteItem(
                    group=group,
                    result=evaluation,
                    product=product.product,
                    subsegment=product.subsegment,
                    municipality=product.municipality,
                    capacity=product.capacity_mbps,
                    sensitivity=product.sensitivity,
                    price_per_mbps=product.price_per_mbps,
                    initial_income=product.initial_income,
                    initial_capex=product.initial_capex,
                    is_direct=product.is_direct
                )
            )
        models.GroupQuoteItem.objects.bulk_create(items)
        return quote