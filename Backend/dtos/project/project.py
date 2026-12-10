from dataclasses import dataclass
from abc import ABC, abstractmethod
from decimal import Decimal
from Backend.utils import ZERO, ONE, TWO, THOUSAND, to_decimal, thousands

@dataclass(kw_only=True)
class Project(ABC):
    contract_time: int
    initial_income: Decimal = ZERO
    initial_capex: Decimal = ZERO

    @abstractmethod
    def calculate_capex_breakdown(self,variables) -> dict[str, Decimal]:
        raise NotImplementedError

    @abstractmethod
    def calculate_opex_breakdown(self,variables) -> dict[str, Decimal]:
        raise NotImplementedError

    @abstractmethod
    def calculate_monthly_income(self, variables, capex: Decimal, opex: Decimal) -> Decimal:
        raise NotImplementedError

    def calculate_periodic_opex_breakdown(
        self,
        variables,
        monthly_income: Decimal
    ) -> dict[int, dict[str, Decimal]]:
        return {}

    def get_commission_cartera (self, variables) -> Decimal:
        raise NotImplementedError

@dataclass(kw_only=True)
class TelcoProject(Project):
    capacity_mbps: Decimal
    product_type: str
    product: str
    subsegment: str
    sensitivity: Decimal = Decimal("1")
    price_per_mbps: Decimal | None = None
    isDirect : bool = False

    def __post_init__(self):
        self.capacity_mbps = to_decimal(self.capacity_mbps)
        self.initial_income = to_decimal(self.initial_income)
        self.initial_capex = to_decimal(self.initial_capex)
        self.sensitivity = to_decimal(self.sensitivity)
        self.price_per_mbps = to_decimal(self.price_per_mbps) if self.price_per_mbps is not None else None

    def calculate_capex_breakdown(self, variables):
        web_capex = (
            self.capacity_mbps
            * self.contract_time
            * variables.trm
            * variables.web_capex
        )
        return {
            "web_capex": web_capex,
            "initial_capex": self.initial_capex,
            "unforeseen_capex": (
                self.initial_capex + web_capex
            ) * variables.unforeseen_capex
        }

    def calculate_opex_breakdown(self, variables):
        products_without_eth_output = {
            "canal nacional",
            "canal nacional ethernet sin uk",
            "iru de capacidad",
            "red ip"
        }
        product_name = self.product.strip().casefold()
        breakdown = {
            "call_center": variables.call_center if self.subsegment.strip().casefold() != 'wholesale' else variables.call_center_ws,
            "oym": variables.oym,
            "poles": variables.poles * variables.trm,
            "ducts": variables.ducts * variables.trm,
            "distribution": variables.distribution,
            "collection": variables.collection
        }
        if product_name not in products_without_eth_output:
            breakdown["eth_output"] = (
                self.capacity_mbps
                * variables.trm
                * variables.eth_output_mbps
            )
        operational_risk_base = sum(
            (
                breakdown[key]
                for key in ("poles", "ducts", "oym", "call_center")
            ),
            ZERO
        )
        breakdown["operational_risk"] = (
            operational_risk_base
            * variables.operational_risk
        )
        return breakdown

    def calculate_monthly_income(self, variables, capex: Decimal, opex: Decimal) -> Decimal:
        if self.price_per_mbps is not None:
            return thousands(self.capacity_mbps * self.price_per_mbps)
        factor = variables.margin_factor * self.sensitivity
        commission_factor = self.get_commission_factor(variables)
        base_monthly_cost = (capex / Decimal(self.contract_time) + opex)
        denominator = ONE - (commission_factor * factor)
        if denominator <= ZERO:
            raise ValueError("El factor de comisión genera un precio inválido.")
        price_monthly = (base_monthly_cost * factor / denominator)
        return thousands(price_monthly)

    def get_commission_factor(self, variables) -> Decimal:
        if self.contract_time < 18:
            prefix = "com12"
        elif self.contract_time < 24:
            prefix = "com18"
        elif self.contract_time < 36:
            prefix = "com24"
        else:
            prefix = "com36"
        suffix = "dir" if self.isDirect else "age"
        return getattr(variables, f"{prefix}_{suffix}") 
    
    def calculate_periodic_opex_breakdown(self,variables, monthly_income: Decimal, nrc : Decimal):
        fcv = monthly_income * Decimal(self.contract_time)
        commission_factor = self.get_commission_factor(variables)
        commission_total = (fcv + nrc) * commission_factor
        monthly_commission = commission_total / TWO
        return {
            1: {"commission": monthly_commission},
            3: {"commission": monthly_commission},
        }

    def get_commission_cartera (self, variables) -> Decimal:
        return variables.cartera if self.subsegment.strip().casefold() != 'wholesale' else variables.cartera_ws

@dataclass(kw_only=True)
class MultiTelcoProject(Project):
    products: list[TelcoProject]
    def __post_init__(self):
        self.initial_income = to_decimal(self.initial_income)
        self.initial_capex = to_decimal(self.initial_capex)
        if not self.products:
            raise ValueError("El proyecto debe contener al menos un producto.")
        if any(product.contract_time != self.contract_time for product in self.products):
            raise ValueError("Todos los productos deben tener el mismo tiempo contractual.")
        if any( product.initial_income != 0 or product.initial_capex != 0 for product in self.products):
            raise ValueError("Los valores iniciales deben asignarse al proyecto global.")
        
    @property
    def capacity_mbps(self):
        return sum(
            (product.capacity_mbps for product in self.products),
            ZERO
        )

    @staticmethod
    def _aggregate_breakdowns(breakdowns):
        result = {}
        for breakdown in breakdowns:
            for concept, value in breakdown.items():
                result[concept] = (
                    result.get(concept, ZERO) + to_decimal(value)
                )

        return result

    def calculate_capex_breakdown(self, variables):
        breakdown = self._aggregate_breakdowns([
            product.calculate_capex_breakdown(variables)
            for product in self.products
        ])
        breakdown["initial_capex"] = (
            breakdown.get("initial_capex", ZERO)
            + self.initial_capex
        )
        return breakdown

    def calculate_opex_breakdown(self, variables):
        return self._aggregate_breakdowns([
            product.calculate_opex_breakdown(variables)
            for product in self.products
        ])

    def calculate_monthly_income(self, variables, capex, opex):
        total_income = ZERO
        for product in self.products:
            product_capex = sum(
                product.calculate_capex_breakdown(variables).values(),
                ZERO
            )
            product_opex = sum(
                product.calculate_opex_breakdown(variables).values(),
                ZERO
            )
            total_income += product.calculate_monthly_income(
                variables,
                product_capex,
                product_opex
            )
        return total_income

    def calculate_periodic_opex_breakdown(self, variables, monthly_income):
        breakdowns = []
        for product in self.products:
            product_capex = sum(
                product.calculate_capex_breakdown(variables).values(),
                ZERO
            )
            product_opex = sum(
                product.calculate_opex_breakdown(variables).values(),
                ZERO
            )
            product_income = product.calculate_monthly_income(
                variables,
                product_capex,
                product_opex
            )
            breakdowns.append(
                product.calculate_periodic_opex_breakdown(
                    variables,
                    product_income
                )
            )

        result = {}

        for breakdown in breakdowns:
            for period, concepts in breakdown.items():
                result.setdefault(period, {})

                for concept, value in concepts.items():
                    result[period][concept] = (
                        result[period].get(concept, ZERO) + value
                    )

        return result

@dataclass
class ProjectEconomics:
    capex_breakdown: dict[str, Decimal]
    opex_breakdown: dict[str, Decimal]
    periodic_opex_breakdown: dict[int, dict[str, Decimal]]
    capex: Decimal
    opex_monthly: Decimal
    monthly_income: Decimal
    contract_time: int
    initial_income: Decimal


class ProjectEconomicsBuilder:

    @staticmethod
    def build(project, variables):
        capex_breakdown = project.calculate_capex_breakdown(variables)
        opex_breakdown = project.calculate_opex_breakdown(variables)
        capex = sum(capex_breakdown.values(), ZERO)
        opex = sum(opex_breakdown.values(), ZERO)
        monthly_income = project.calculate_monthly_income(
            variables,
            capex,
            opex
        )
        periodic_opex_breakdown = (
            project.calculate_periodic_opex_breakdown(
                variables,
                monthly_income,
                project.initial_income
            )
        )

        return ProjectEconomics(
            capex_breakdown=capex_breakdown,
            opex_breakdown=opex_breakdown,
            periodic_opex_breakdown=periodic_opex_breakdown,
            capex=capex,
            opex_monthly=opex,
            monthly_income=monthly_income,
            contract_time=project.contract_time,
            initial_income=project.initial_income
        )