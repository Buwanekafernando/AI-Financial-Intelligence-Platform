from decimal import Decimal as D

import pytest

from app.financial.accounts_v1 import ACCOUNTS
from app.financial.rules_v1 import evaluate
from app.financial.metrics_v1 import calculate, change


def sample(kind):
    result = {code: D(0) for code, a in ACCOUNTS.items() if a["statement_type"] == kind and a["required"]}
    result.update({k: D(v) for k,v in {
        "income": dict(IS_REVENUE=1000000, IS_COGS=400000, IS_OPEX=200000, IS_DA=50000,
                       IS_OTHER_OP_INCOME=10000, IS_OTHER_OP_EXPENSE=10000, IS_FINANCE_INCOME=5000,
                       IS_FINANCE_COST=55000, IS_TAX=60000, IS_NET_CREDIT_SALES=800000, IS_INTEREST_EXPENSE=50000),
        "balance": dict(BS_CASH=250000, BS_RECEIVABLES=150000, BS_INVENTORY=200000, BS_OTHER_CA=50000,
                        BS_PPE=500000, BS_INTANGIBLES=50000, BS_PAYABLES=100000, BS_SHORT_DEBT=100000,
                        BS_OTHER_CL=50000, BS_LONG_DEBT=300000, BS_OTHER_NCL=50000,
                        BS_SHARE_CAPITAL=350000, BS_RETAINED_EARNINGS=250000),
        "cash_flow": dict(CF_OPENING_CASH=100000, CF_OPERATING=300000, CF_INVESTING=-100000,
                          CF_FINANCING=-50000, CF_CLOSING_CASH=250000, CF_CAPEX=100000),
    }[kind].items()})
    return result


def facts():
    data = {}
    for kind in ("income", "balance", "cash_flow"):
        values = sample(kind)
        totals, issues = evaluate(kind, values)
        assert not issues
        data.update(values)
        data.update(totals)
    return data


@pytest.mark.parametrize("key,expected", {
    "gross_profit_margin":"60","operating_profit_margin":"35","net_profit_margin":"24",
    "return_on_assets":"21.8181818182","return_on_equity":"43.6363636364",
    "asset_turnover":"0.9090909091","inventory_turnover":"2.2222222222","receivables_turnover":"6.4",
    "current_ratio":"2.6","quick_ratio":"1.6","cash_ratio":"1","working_capital":"400000",
    "debt_to_equity":"0.6666666667","debt_to_assets":"33.3333333333","interest_coverage":"7",
    "free_cash_flow":"200000","operating_cash_flow_margin":"30","revenue_growth":"25",
    "net_profit_growth":"20","operating_expense_growth":"30",
}.items())
def test_vector(key, expected):
    opening = dict(total_assets=D(1000000), total_equity=D(500000),
                   BS_INVENTORY=D(160000), BS_RECEIVABLES=D(100000))
    prior = dict(revenue=D(800000), net_profit=D(200000), operating_expenses=D(200000))
    results = calculate(facts(), opening, prior)
    assert len(results) == 20
    assert results[key]["value"] == D(expected)


@pytest.mark.parametrize("code", [k for k, a in ACCOUNTS.items() if a["required"]])
def test_completeness(code):
    kind = ACCOUNTS[code]["statement_type"]
    data = sample(kind)
    del data[code]
    assert evaluate(kind, data)[1][0]["validation_code"] == "REQUIRED_ACCOUNT_MISSING"
    totals, issues = evaluate(kind, data, {code})
    assert bool(totals) == ACCOUNTS[code]["allow_na"]


@pytest.mark.parametrize("kind,code", [("balance","BS_CASH"), ("cash_flow","CF_CLOSING_CASH"),
                                        ("income","IS_REPORTED_NET_PROFIT")])
def test_exact_difference(kind, code):
    data = sample(kind)
    data[code] = data.get(code, D(240000)) + D("0.0001")
    assert evaluate(kind, data)[1][0]["difference"] == D("0.0001")


def test_undefined():
    data = facts()
    del data["CF_CAPEX"], data["IS_NET_CREDIT_SALES"]
    data.update(total_equity=D(-5), revenue=D(0), current_liabilities=D(0))
    metrics = calculate(data, {}, {})
    for key in ("debt_to_equity", "return_on_assets", "current_ratio", "net_profit_margin",
                "free_cash_flow", "receivables_turnover", "revenue_growth"):
        assert metrics[key]["value"] is None and metrics[key]["reason"]


@pytest.mark.parametrize("old,new,reason", [(0,10,"ZERO_BASELINE"), (-10,1,"RETURN_TO_PROFIT"),
                                            (-10,-5,"LOSS_NARROWED"), (10,-1,"MOVED_INTO_LOSS")])
def test_changes(old,new,reason):
    assert change(D(new), D(old)) == dict(absolute=new-old, percentage=None, reason=reason)


def test_losses():
    data = sample("income")
    data.update(IS_REVENUE=D("0.0001"), IS_NET_CREDIT_SALES=D(0))
    totals, issues = evaluate("income", data)
    assert totals["net_profit"] == D("-759999.9999")
    assert issues[0]["severity"] == "warning"
