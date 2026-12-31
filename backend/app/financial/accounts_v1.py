"""Frozen v1 vocabulary. Add a new version for semantic changes."""
from uuid import NAMESPACE_URL, uuid5

# Each group lists mutually exclusive components unless marked supplemental or reported.
GROUPS = {
    "income": {
        "revenue": "REVENUE",
        "direct": "COGS",
        "operating": "OPEX DA OTHER_OP_INCOME OTHER_OP_EXPENSE",
        "finance": "FINANCE_INCOME FINANCE_COST",
        "nonoperating": "OTHER_NONOP_INCOME OTHER_NONOP_EXPENSE",
        "tax": "TAX",
        "supplemental": "NET_CREDIT_SALES INTEREST_EXPENSE",
        "reported": "REPORTED_GROSS_PROFIT REPORTED_OPERATING_PROFIT REPORTED_PBT REPORTED_NET_PROFIT",
    },
    "balance": {
        "current_assets": "CASH RECEIVABLES INVENTORY OTHER_CA",
        "noncurrent_assets": "PPE INTANGIBLES OTHER_NCA",
        "current_liabilities": "PAYABLES SHORT_DEBT OTHER_CL",
        "noncurrent_liabilities": "LONG_DEBT OTHER_NCL",
        "equity": "SHARE_CAPITAL RETAINED_EARNINGS OTHER_EQUITY",
        "reported": "REPORTED_TOTAL_ASSETS REPORTED_TOTAL_LIABILITIES REPORTED_TOTAL_EQUITY",
    },
    "cash_flow": {
        "cash": "OPENING_CASH OPERATING INVESTING FINANCING FX_EFFECT CLOSING_CASH",
        "supplemental": "CAPEX",
        "reported": "REPORTED_NET_MOVEMENT",
    },
}
PREFIX = {"income": "IS", "balance": "BS", "cash_flow": "CF"}
CORE = set("IS_REVENUE IS_COGS IS_OPEX IS_TAX BS_CASH BS_RETAINED_EARNINGS "
           "CF_OPENING_CASH CF_OPERATING CF_INVESTING CF_FINANCING CF_FX_EFFECT CF_CLOSING_CASH".split())
SIGNED = set("BS_RETAINED_EARNINGS BS_OTHER_EQUITY CF_OPERATING CF_INVESTING CF_FINANCING CF_FX_EFFECT".split())
DEDUCTIONS = set("COGS OPEX DA OTHER_OP_EXPENSE FINANCE_COST OTHER_NONOP_EXPENSE TAX".split())
LABELS = {"DA": "Depreciation and amortization", "COGS": "Cost of goods sold",
          "OPEX": "Operating expenses", "PPE": "Property, plant and equipment",
          "CAPEX": "Capital expenditure", "CASH": "Cash and cash equivalents",
          "TAX": "Income tax", "RECEIVABLES": "Trade receivables", "PAYABLES": "Trade payables",
          "SHORT_DEBT": "Short-term borrowings", "LONG_DEBT": "Long-term borrowings",
          "OTHER_CA": "Other current assets", "OTHER_NCA": "Other non-current assets",
          "OTHER_CL": "Other current liabilities", "OTHER_NCL": "Other non-current liabilities"}


def definitions():
    for kind, categories in GROUPS.items():
        for group, names in categories.items():
            for name in names.split():
                code = PREFIX[kind] + "_" + name
                component = group not in ("reported", "supplemental")
                yield dict(
                    id=uuid5(NAMESPACE_URL, "afi/v1/" + code), code=code,
                    name=LABELS.get(name, name.replace("_", " ").capitalize()),
                    statement_type=kind, category=group, taxonomy_version="1",
                    account_kind="component" if component else group,
                    signed=code in SIGNED or group == "reported",
                    required=component, allow_na=component and code not in CORE,
                    calculation_role=("deduct" if name in DEDUCTIONS else "add") if component else group,
                )


ACCOUNTS = {row["code"]: row for row in definitions()}
