from Backend import models
from Backend.dtos import PricingRecommendation
from django.db import transaction


class QuoteLogService:

    @staticmethod
    def _save_evaluation(result_dto):
        if result_dto.financial_cashflow is None:
            raise ValueError("La evaluación no contiene información del flujo de caja.")
        evaluation = models.EvaluationResult.from_dto(result_dto)
        evaluation.save()
        cashflow = models.FinancialCashFlow.from_dto(
            evaluation=evaluation,
            dto=result_dto.financial_cashflow
        )
        cashflow.save()
        return evaluation

    @staticmethod
    def _generate_code(prefix):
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
        prefixes = {
            'INDIVIDUAL': 'COI',
            'GROUP': 'COG'
        }
        prefix = prefixes[quote_type]
        code = QuoteLogService._generate_code(prefix)
        return models.QuoteLog.objects.create(
            code=code,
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
    def create_group(result, project, product_details, user):
        if result.products is None:
            raise ValueError("La evaluación grupal no contiene resultados individuales.")
        if not (len(project.products) == len(result.products) == len(product_details)):
            raise ValueError(
                "La cantidad de proyectos, resultados y detalles comerciales "
                "no coincide."
            )
        # 1. Guardar evaluación consolidada y su flujo de caja
        consolidated_result = QuoteLogService._save_evaluation(result)
        # 2. Crear cabecera de cotización
        quote = QuoteLogService._create_quote_log(
            contract_time=project.contract_time,
            user=user,
            quote_type='GROUP'
        )
        # 3. Crear detalle grupal
        group = models.GroupQuote.objects.create(
            quote=quote,
            consolidated_result=consolidated_result
        )
        # 4. Guardar cada sede y su evaluación individual
        for product, product_result, details in zip(
            project.products,
            result.products,
            product_details,
            strict=True
        ):
            evaluation = QuoteLogService._save_evaluation(product_result)
            models.GroupQuoteItem.objects.create(
                group=group,
                result=evaluation,
                municipality=details['municipality'],
                product=details['product'],
                subsegment=details['subsegment'],
                capacity=product.capacity_mbps,
                sensitivity=product.sensitivity,
                price_per_mbps=product.price_per_mbps,
                initial_income=product.initial_income,
                initial_capex=product.initial_capex,
                is_direct=product.isDirect
            )
        return quote

#
# EOF
#