from dataclasses import dataclass
from abc import ABC, abstractmethod
from decimal import Decimal
from Backend.utils import ZERO, ONE, TWO, THOUSAND, to_decimal, thousands

@dataclass(kw_only=True)
class Project(ABC):
    contract_time: int

    @abstractmethod
    def calculate_capex_breakdown(self,variables, include_network_capex: bool = True) -> dict[str, Decimal]:
        raise NotImplementedError

    @abstractmethod
    def calculate_opex_breakdown(self,variables) -> dict[str, Decimal]:
        raise NotImplementedError

    @abstractmethod
    def calculate_monthly_income(self, variables, capex: Decimal, opex: Decimal) -> Decimal:
        raise NotImplementedError

    @abstractmethod
    def calculate_charges(self, variables, income: Decimal, nrc: Decimal, opex: Decimal) -> dict[str, Decimal]:
        raise NotImplementedError

    def calculate_periodic_opex_breakdown(self, variables, monthly_income: Decimal, nrc : Decimal = ZERO) -> dict[int, dict[str, Decimal]]:
        return {}

@dataclass(kw_only=True)
class TelcoProject(Project):
    initial_income: Decimal = ZERO
    initial_capex: Decimal = ZERO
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

    def calculate_capex_breakdown(self, variables, include_network_capex: bool = True):
        web_capex = ZERO
        if include_network_capex and self.initial_capex == ZERO:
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
    
    def calculate_periodic_opex_breakdown(self,variables, monthly_income: Decimal, nrc : Decimal = ZERO):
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

    def calculate_charges(self, variables, income: Decimal, nrc: Decimal, opex: Decimal) -> dict[str, Decimal]:
        taxable_income = income + nrc
        fontic = variables.fontic * taxable_income
        ica = variables.ica * taxable_income
        cartera = (
            self.get_commission_cartera(variables)
            * taxable_income
        )
        gmf = variables.gmf * (opex + ica + fontic)
        return {
            "gmf": gmf,
            "fontic": fontic,
            "ica": ica,
            "cartera": cartera
        }

@dataclass(kw_only=True)
class MultiTelcoProject(Project):
    products: list[TelcoProject]
    def __post_init__(self):
        if not self.products:
            raise ValueError("El proyecto debe contener al menos un producto.")
        if any(
            product.contract_time != self.contract_time
            for product in self.products
        ):
            raise ValueError(
                "Todos los productos deben tener el mismo tiempo contractual."
            )
        if len({product.isDirect for product in self.products}) > 1:
            raise ValueError(
                "Todos los productos deben tener la misma modalidad de venta."
            )
        
    @property
    def capacity_mbps(self):
        return sum(
            (product.capacity_mbps for product in self.products),
            ZERO
        )
    
    @property
    def initial_capex(self):
        return sum(
            (product.initial_capex for product in self.products),
            ZERO
        )

    @property
    def initial_income(self):
        return sum(
            (product.initial_income for product in self.products),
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

    def calculate_capex_breakdown(self, variables, include_network_capex: bool = True):
        breakdown = self._aggregate_breakdowns([
            product.calculate_capex_breakdown(variables, include_network_capex)
            for product in self.products
        ])
        return breakdown

    def calculate_opex_breakdown(self, variables):
        return self._aggregate_breakdowns([
            product.calculate_opex_breakdown(variables)
            for product in self.products
        ])

    def calculate_monthly_income(self, variables, capex, opex):
        return sum(
        (
            self._calculate_product_monthly_income(product, variables)
            for product in self.products
        ),
        ZERO
    )

    def calculate_charges(self, variables, income: Decimal, nrc: Decimal, opex: Decimal) -> dict[str, Decimal]:
        taxable_income = income + nrc
        fontic = variables.fontic * taxable_income
        ica = variables.ica * taxable_income

        # Distribuir el ingreso evaluado entre productos
        # conservando la proporción de sus ingresos calculados.
        product_incomes = [
            (product, self._calculate_product_monthly_income(product, variables))
            for product in self.products
        ]

        calculated_income = sum(
            (product_income for _, product_income in product_incomes),
            ZERO
        )

        if calculated_income > ZERO:
            income_factor = income / calculated_income
        elif income == ZERO:
            income_factor = ZERO
        else:
            raise ValueError(
                "No es posible distribuir el ingreso evaluado entre los productos."
            )

        cartera = ZERO

        for product, product_income in product_incomes:
            evaluated_product_income = product_income * income_factor

            cartera += (
                product.get_commission_cartera(variables)
                * (evaluated_product_income + product.initial_income)
            )

        gmf = variables.gmf * (opex + ica + fontic)

        return {
            "gmf": gmf,
            "fontic": fontic,
            "ica": ica,
            "cartera": cartera
        }

    def calculate_periodic_opex_breakdown(self, variables, monthly_income: Decimal, nrc: Decimal = ZERO):
        commission_factor = self.products[0].get_commission_factor(variables)
        fcv = monthly_income * Decimal(self.contract_time)
        commission_total = (
            fcv + nrc
        ) * commission_factor
        monthly_commission = commission_total / TWO
        return {
            1: {"commission": monthly_commission},
            3: {"commission": monthly_commission}
        }

    def _calculate_product_monthly_income(self, product, variables):
        product_capex = sum(product.calculate_capex_breakdown(variables).values(), ZERO)
        product_opex = sum(product.calculate_opex_breakdown(variables).values(), ZERO)
        return product.calculate_monthly_income(
            variables,
            product_capex,
            product_opex
        )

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
        periodic_opex_breakdown = project.calculate_periodic_opex_breakdown(
            variables,
            monthly_income,
            project.initial_income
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