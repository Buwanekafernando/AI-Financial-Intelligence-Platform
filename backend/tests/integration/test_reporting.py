from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from sqlalchemy import text

from tests.integration.test_platform import account, tenant, PERIOD
from tests.test_rules import sample


def create_period(client, headers, root, year=2026):
    payload = dict(PERIOD, start_date=f"{year}-01-01", end_date=f"{year}-12-31")
    r = client.post(root + "/periods", headers=headers, json=payload)
    assert r.status_code == 201
    return root + "/periods/" + r.json()["id"]


@pytest.fixture
def org(client):
    _, headers, root, _ = tenant(client)
    return headers, root, create_period(client, headers, root)


def draft(client, headers, path, kind="income", values=None):
    values = sample(kind) if values is None else values
    r = client.post(path + "/statements", headers=headers, json={
        "statement_type": kind, "lines": [{"code": k, "amount": str(v)} for k,v in values.items()]
    })
    assert r.status_code == 201, r.text
    return path + "/statements/" + r.json()["id"]


def submit(client, h, url, version=1):
    r = client.post(url + f"/submit?version={version}", headers=h)
    assert r.status_code == 200, r.text


def approve(client, h, url):
    submit(client,h,url)
    assert client.post(url + "/approve", headers=h).status_code == 200
    return url


def test_complete_flow(client, org):
    h, root, p = org
    prior = create_period(client,h,root,2025)
    for path in (prior,p):
        for kind in ("income","balance","cash_flow"):
            url = draft(client,h,path,kind)
            checks = client.post(url + "/validate", headers=h)
            assert checks.status_code == 200 and all(x["severity"] == "warning" for x in checks.json())
            approve(client,h,url)
    result = client.get(p + "/financial-ratios", headers=h).json()
    assert len(result["source_revisions"]) == 3
    assert len(result["metrics"]) == 20
    assert result["metrics"]["net_profit_margin"]["value"] == 24
    assert result["metrics"]["return_on_assets"]["value"] == 20
    assert result["metrics"]["revenue_growth"]["value"] == 0
    delta = client.get(p + "/financial-comparisons?previous_period_id=" + prior.split("/")[-1], headers=h).json()
    assert delta["changes"]["revenue"]["absolute"] == 0
    assert len(delta["previous"]["source_revisions"]) == 3
    assert client.patch(url+"?version=3",headers=h,json={"notes":"x"}).status_code == 409
    assert client.post(p+"/close",headers=h).status_code == 200
    assert client.post(url+"/revisions",headers=h).status_code == 409
    assert client.post(p+"/reopen",headers=h,json={"reason":" "}).status_code == 422
    assert client.post(p+"/reopen",headers=h,json={"reason":"Correction"}).status_code == 200
    successor = client.post(url+"/revisions",headers=h).json()
    assert successor["revision_number"] == 2
    approve(client,h,p+"/statements/"+successor["id"])
    assert client.get(url,headers=h).json()["status"] == "superseded"
    actions = {x["action"] for x in client.get(p+"/audit-events",headers=h).json()}
    assert {"period_reopened","superseded","approved","revision_created"} <= actions


def test_draft(client, org):
    h, root, p = org
    url = draft(client,h,p,values={})
    assert client.post(p+"/close",headers=h).status_code == 409
    assert client.patch(root, headers=h,json={"base_currency":"USD"}).status_code == 409
    assert client.patch(p,headers=h,json={"end_date":"2026-10-31"}).status_code == 409
    assert client.post(url+"/submit?version=1",headers=h).status_code == 422
    r = client.post(url+"/validate",headers=h)
    assert r.json()[0]["validation_code"] == "REQUIRED_ACCOUNT_MISSING"
    assert client.get(url+"/validation-results",headers=h).json()
    for invalid in [dict(code="BS_CASH",amount=0),dict(code="IS_REVENUE",state="not_applicable",notes="N/A"),
                    dict(code="IS_REVENUE",amount="-1"),dict(code="IS_REVENUE",amount="0.00001"),
                    dict(code="IS_REVENUE",amount=True),dict(code="INVALID",amount=0)]:
        assert client.post(url+"/lines?version=1",headers=h,json=invalid).status_code == 422
    line = dict(code="IS_DA",state="not_applicable",notes="No depreciable assets")
    r = client.post(url+"/lines?version=1",headers=h,json=line)
    assert r.status_code == 201
    key = r.json()["lines"][0]["id"]
    assert client.post(url+"/lines?version=2",headers=h,json=line).status_code == 409
    assert client.patch(url+"?version=1",headers=h,json={"notes":"stale"}).status_code == 409
    assert client.delete(url+"/lines/"+key+"?version=2",headers=h).status_code == 204


def test_reject(client, org):
    h,_,p = org
    bad = dict(sample("balance"),BS_CASH=0)
    url = draft(client,h,p,"balance",bad)
    assert client.post(url+"/submit?version=1",headers=h).status_code == 422
    assert client.post(url+"/approve",headers=h).status_code == 409
    other = draft(client,h,p)
    submit(client,h,other)
    assert client.post(other+"/reject",headers=h,json={"reason":"Check source"}).status_code == 200
    assert client.post(other+"/revisions",headers=h).status_code == 201
    assert client.post(other+"/revisions",headers=h).status_code == 409


def test_batch(client, org):
    h,_,p = org
    originals = {kind: approve(client,h,draft(client,h,p,kind)) for kind in ('balance','cash_flow')}
    keys = []
    for kind, changes in [("balance", {"BS_CASH":250001,"BS_OTHER_CA":49999}),
                          ("cash_flow", {"CF_CLOSING_CASH":250001,"CF_FX_EFFECT":1})]:
        url = originals[kind]
        new = client.post(url+"/revisions",headers=h).json()
        path = p+"/statements/"+new["id"]
        for version,(code,amount) in enumerate(changes.items(),1):
            key = next(x["id"] for x in new["lines"] if x["code"] == code)
            assert client.patch(path+f"/lines/{key}?version={version}",headers=h,
                                json=dict(code=code,amount=amount)).status_code == 200
        submit(client,h,path,3)
        assert client.post(path+"/approve",headers=h).status_code == 422
        keys.append(new["id"])
    assert client.post(p+"/statements/approve-batch",headers=h,json={"statement_ids":keys}).status_code == 200


def test_concurrent(client, org):
    h,_,p = org
    url = draft(client,h,p)
    submit(client,h,url)
    with ThreadPoolExecutor(2) as pool:
        def race(path):
            jobs = [pool.submit(client.post,path,headers=h) for _ in range(2)]
            return sorted(job.result().status_code for job in jobs)
        assert race(url+"/approve") == [200,409]
        assert race(url+"/revisions") == [201,409]


@pytest.mark.parametrize("role",["viewer","analyst","admin"])
def test_roles_and_isolation(client, org, role):
    h,root,p = org
    data, other, foreign,_ = tenant(client)
    fp = create_period(client,other,foreign)
    url = draft(client,h,p)
    key = url.split("/")[-1]
    for target in (url, fp+"/statements/"+key):
        assert client.get(target,headers=other).status_code == 404
        assert client.post(target+"/approve",headers=other).status_code == 404
        assert client.patch(target+"?version=1",headers=other,json={"notes":"x"}).status_code == 404
    client.post(root+"/members",headers=h,json={"email":data["email"],"role":role})
    assert client.get(url,headers=other).status_code == 200
    assert client.post(p+"/reopen",headers=other,json={"reason":"x"}).status_code == 403
    if role == "viewer":
        assert client.post(url+"/submit?version=1",headers=other).status_code == 403
        submit(client,h,url)
    else:
        submit(client,other,url)
    assert client.post(url+"/approve",headers=other).status_code == (200 if role=="admin" else 403)


def test_snapshot_serialization(client, org, monkeypatch):
    from threading import Event
    from app.services import analysis
    h,_,p = org
    old = approve(client,h,draft(client,h,p))
    new = client.post(old+"/revisions",headers=h).json()
    url = p+"/statements/"+new["id"]
    line = next(x for x in new["lines"] if x["code"] == "IS_REVENUE")
    client.patch(url+"/lines/"+line["id"]+"?version=1", headers=h,
                 json=dict(code="IS_REVENUE",amount=2000000)).raise_for_status()
    submit(client,h,url,2)
    loaded, release = Event(), Event()
    original = analysis.facts

    def pause(*args):
        data = original(*args)
        loaded.set()
        assert release.wait(10)
        return data

    monkeypatch.setattr(analysis,"facts",pause)
    with ThreadPoolExecutor(2) as pool:
        read = pool.submit(client.get,p+"/financial-ratios",headers=h)
        assert loaded.wait(10)
        write = pool.submit(client.post,url+"/approve",headers=h)
        try:
            assert not write.done()
        finally:
            release.set()
        snapshot = read.result().json()
        assert snapshot["source_revisions"] == [old.split("/")[-1]]
        assert snapshot["metrics"]["net_profit_margin"]["value"] == 24
        assert write.result().status_code == 200
    after = client.get(p+"/financial-ratios",headers=h).json()
    assert after["source_revisions"] == [new["id"]]
    assert after["metrics"]["net_profit_margin"]["value"] == 62


def test_period_races(client, org):
    h,_,p = org
    url = approve(client,h,draft(client,h,p))
    with ThreadPoolExecutor(2) as pool:
        closing = pool.submit(client.post,p+"/close",headers=h)
        revising = pool.submit(client.post,url+"/revisions",headers=h)
        codes = (closing.result().status_code, revising.result().status_code)
        assert codes in ((200,409),(409,201))
        if codes[0] != 200:
            p = create_period(client,h,org[1],2024)
            client.post(p+"/close",headers=h).raise_for_status()
        jobs = [pool.submit(client.post,p+"/reopen",headers=h,json={"reason":"Correction"}) for _ in range(2)]
        assert sorted(x.result().status_code for x in jobs) == [200,409]


def test_roll_back_and_lineage(client, org, monkeypatch, database):
    from app.services import statements
    from sqlalchemy.exc import IntegrityError
    h,_,p = org
    url = approve(client,h,draft(client,h,p))
    new = client.post(url+"/revisions",headers=h).json()
    path = p+"/statements/"+new["id"]
    submit(client,h,path)
    def fail(*args, **kwargs):
        if args[3] == "approved":
            raise RuntimeError("Audit failure")
        return original(*args, **kwargs)
    original = statements.audit
    monkeypatch.setattr(statements,"audit",fail)
    with pytest.raises(RuntimeError, match="Audit failure"):
        client.post(path+"/approve",headers=h)
    assert client.get(url,headers=h).json()["status"] == "approved"
    assert client.get(path,headers=h).json()["status"] == "submitted"
    _, h2, root2, _ = tenant(client)
    foreign = create_period(client,h2,root2)
    with pytest.raises(IntegrityError), database.begin() as conn:
        conn.execute(text("""INSERT INTO financial_audit_events
            (id,business_id,period_id,statement_id,actor_id,action,resource_type,resource_id,change_summary)
            VALUES (gen_random_uuid(),:business,:period,:statement,:actor,'test','statement',:statement,'{}')
        """),dict(business=root2.split("/")[-1],period=foreign.split("/")[-1],
                  statement=new["id"],actor=new["created_by"]))


def test_revisions_and_metadata(client, org):
    h, root, p = org
    assert len(client.get(root+"/financial-accounts",headers=h).json()) == 43
    assert client.get(root+"/financial-accounts/IS_DA",headers=h).json()["taxonomy_version"] == "1"
    url = draft(client,h,p)
    assert client.post(p+"/statements",headers=h,json={"statement_type":"income"}).status_code == 409
    assert client.patch(url+"?version=1",headers=h,json={"notes":"verified"}).status_code == 200
    assert client.get(url+"/lines?limit=1",headers=h).json()[0]["code"]
    assert len(client.get(url+"/revisions",headers=h).json()) == 1
    assert client.get(url+"/audit-events",headers=h).json()
    assert client.get(p+"/financial-ratios/current_ratio",headers=h).json()["metrics"]["current_ratio"]["value"] is None
    assert client.get(p+"/financial-comparisons?previous_period_id="+p.split("/")[-1],
                      headers=h).json()["reason"] == "INCOMPARABLE_PERIODS"


def test_taxonomy_and_boundary(client,org):
    from app.financial.accounts_v1 import ACCOUNTS
    from decimal import Decimal
    import json
    h,root,p = org
    catalog = client.get(root+"/financial-accounts",headers=h).json()
    for row in catalog:
        code = row["code"]
        assert {k: row[k] for k in ACCOUNTS[code]} == {
            **ACCOUNTS[code], "id":str(ACCOUNTS[code]["id"])
        }
    for token, status in [("9999999999999999.99991",422),("9999999999999999.9999",201)]:
        body = '{"statement_type":"income","lines":[{"code":"IS_REVENUE","amount":'+token+'}]}'
        r = client.post(p+"/statements",content=body,headers={**h,"Content-Type":"application/json"})
        assert r.status_code == status
    assert json.loads(r.text,parse_float=Decimal)["lines"][0]["amount"] == Decimal(token)


def test_currency_and_scope_not_client_assignable(client,org):
    h,root,p = org
    for key,value in (("currency","USD"),("business_id",str(uuid4())),("reporting_scope","group"),
                      ("status","approved"),("taxonomy_version","0")):
        assert client.post(p+"/statements",headers=h,json={"statement_type":"income", key:value}).status_code == 422


def test_non_applicable_and_zero(client,org):
    h,_,p=org
    values = sample("income")
    del values["IS_DA"]
    url = draft(client,h,p,values=values)
    r = client.post(url+"/lines?version=1",headers=h,json={
        "code":"IS_DA","state":"not_applicable","notes":"No depreciable assets"
    })
    assert r.json()["totals"]["net_profit"] == 290000
    submit(client,h,url,2)
    assert client.post(url+"/approve",headers=h).status_code == 200
    assert client.get(p+"/financial-ratios/net_profit_margin",headers=h).json()["metrics"]["net_profit_margin"]["value"] == 29
