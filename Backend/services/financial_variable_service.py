from Backend.dtos import FinancialVariables
from Backend import models
from Backend.utils import to_decimal, HUNDRED

class FinancialVariableService:

    @staticmethod
    def get_variables(area) -> FinancialVariables:
        variables = {
            item.key: to_decimal(item.value)
            for item in models.FinancialVariable.objects.filter(area=area)
        }

        return FinancialVariables(
            trm=variables["TRM"],
            eth_output_mbps=variables["ETH_OUT"],
            oym=variables["OYM_COST"],
            poles=variables["POSTERIA"],
            ducts=variables["DUCT_RENTAL"],
            call_center=variables["CALL"],
            call_center_ws=variables["CALL_WS"],
            distribution=variables["DIS"],
            collection=variables["COLL_COMM"],
            web_capex=variables["WEB_CAPEX"],
            margin_factor=variables["MARG"],
            gmf=variables["_4x1000"] / 100,
            fontic=variables["FONTIC"] / 100,
            ica=variables["ICA"] / 100,
            cartera=variables["PORTF"] / 100,
            cartera_ws=variables['PORTF_WS'] / HUNDRED,
            monthly_wacc=variables["WACC_M"] / 100,
            wacc=variables["WACC_A"] / 100,
            min_vpn=variables['VPN_MIN'],
            min_margin=variables['MARGIN_MIN'] / 100,
            max_payback=variables['PAYBACK_MAX_RATIO'] / 100,

            operational_risk=variables['OPEX_RISK'] / HUNDRED,
            unforeseen_capex=variables['CAPEX_RISK'] / HUNDRED,

            com12_age=variables['COM12_AGE'] / HUNDRED,
            com18_age=variables['COM18_AGE'] / HUNDRED,
            com24_age=variables['COM24_AGE'] / HUNDRED,
            com36_age=variables['COM36_AGE'] / HUNDRED,
            com12_dir=variables['COM12_DIR'] / HUNDRED,
            com18_dir=variables['COM18_DIR'] / HUNDRED,
            com24_dir=variables['COM24_DIR'] / HUNDRED,
            com36_dir=variables['COM36_DIR'] / HUNDRED,
        )
# VPN_MIN MARGIN_MIN PAYBACK_MAX_RATIO
    @staticmethod
    def update_variable(key: str, value, area):
        variable = models.FinancialVariable.objects.get(
            key=key,
            area=area
        )

        variable.value = to_decimal(value)
        variable.save(update_fields=["value", "updated_at"])

        return variable