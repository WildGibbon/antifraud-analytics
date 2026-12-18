from fastapi import APIRouter, Depends, HTTPException
from starlette.requests import Request
from starlette.responses import RedirectResponse

from src.app.account.dependencies import AccountServiceDep
from src.app.auth.dependencies import require_session
from src.app.templates.templates import templates

router = APIRouter(dependencies=[Depends(require_session)])


@router.get("/accounts")
def search_account(
    request: Request,
    service: AccountServiceDep,
    account: str | None = None,
):
    if account:
        account = account.strip()
        try:
            service.get_transactions(account)
            return RedirectResponse(url=f"/accounts/{account}", status_code=302)
        except Exception:
            return templates.TemplateResponse(
                name="account_search.html",
                context={"account": account, "error": f"'{account}' not found"},
                request=request,
            )

    return templates.TemplateResponse(
        name="account_search.html",
        request=request,
    )


@router.get("/accounts/{account}")
def get_account(
    request: Request,
    account: str,
    service: AccountServiceDep,
):
    try:
        txs = service.get_transactions(account)
    except Exception:
        raise HTTPException(status_code=404)

    return templates.TemplateResponse(
        name="account_info.html",
        context={
            "account": account,
            "txs": txs,
            "total_amount": round(sum(tx.amount for tx in txs), 2),
            "risk_score": service.get_risk_score(account),
            "similar": service.get_similar(account),
            "anomalies": {tx.tx_id: service.get_tx_anomaly(tx.tx_id) for tx in txs},
        },
        request=request,
    )


@router.get("/fraud-related")
def get_fraud_related(
    request: Request,
    service: AccountServiceDep,
):
    return templates.TemplateResponse(
        name="fraud_related.html",
        context=service.get_fraud_related(),
        request=request,
    )
