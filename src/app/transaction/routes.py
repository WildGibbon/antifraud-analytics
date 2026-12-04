from fastapi import APIRouter, Depends
from starlette.requests import Request
from starlette.responses import RedirectResponse

from src.app.auth.dependencies import require_session
from src.app.templates.templates import templates
from src.app.transaction.dependencies import TransactionServiceDep

router = APIRouter(dependencies=[Depends(require_session)])

@router.get("/transactions")
def search_transaction(
        request: Request,
        service: TransactionServiceDep,
        tx_id: str | None = None,
):
    if tx_id:
        try:
            service.get_transaction(tx_id)
            return RedirectResponse(url=f"/transactions/{tx_id}", status_code=302)
        except Exception:
            return templates.TemplateResponse(
                name="transaction_search.html",
                context={"tx_id": tx_id, "error": f"'{tx_id}' not found"},
                request=request,
            )

    return templates.TemplateResponse(
        name="transaction_search.html",
        request=request,
    )


@router.get("/transactions/{tx_id}")
def get_transaction(
        request: Request,
        tx_id,
        service: TransactionServiceDep,
):
    tx = service.get_transaction(tx_id)

    return templates.TemplateResponse(
        name="transaction_info.html",
        context={"tx": tx},
        request=request
    )

