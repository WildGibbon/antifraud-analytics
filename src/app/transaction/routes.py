from typing import Annotated, List

from fastapi import APIRouter, Depends, Form
from starlette.requests import Request
from starlette.responses import RedirectResponse

from src.app.auth.dependencies import require_session, require_min_role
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
        tx_id: str,
        service: TransactionServiceDep,
):
    tx = service.get_transaction(tx_id)
    ticket = service.get_ticket(tx_id)
    anomaly = service.get_anomaly(tx_id)

    return templates.TemplateResponse(
        name="transaction_info.html",
        context={"tx": tx, "ticket": ticket, "anomaly": anomaly},
        request=request
    )

@router.get(
    path="/transactions/{tx_id}/ticket",
    dependencies=[Depends(require_min_role("moderator"))]
)
def get_transaction_ticket(
        request: Request,
        tx_id: str,
        service: TransactionServiceDep,
):
    tx = service.get_transaction(tx_id)
    ticket = service.get_ticket(tx_id)

    return templates.TemplateResponse(
        name="transaction_ticket.html",
        context={"tx": tx, "ticket": ticket},
        request=request
    )

@router.post(
    path="/api/transactions/{tx_id}/ticket",
    dependencies=[Depends(require_min_role("moderator"))],
)
def edit_transaction_ticket(
        tx_id: str,
        service: TransactionServiceDep,
        comment: Annotated[str, Form()],
        frozen: Annotated[bool, Form()] = False,
        flagged_fraud: Annotated[bool, Form()] = False,
):
    service.update_ticket(tx_id, frozen, flagged_fraud, comment)

    return RedirectResponse(
        url=f"/transactions/{tx_id}",
        status_code=303
    )

@router.post(
    path="/api/transactions/{tx_id}/ticket/create",
    dependencies=[Depends(require_min_role("admin"))],
)
def create_transaction_ticket(
        tx_id: str,
        service: TransactionServiceDep,
):
    service.create_ticket(tx_id)

    return RedirectResponse(
        url=f"/transactions/{tx_id}/ticket",
        status_code=303
    )

@router.post(
    path="/api/transactions/{tx_id}/ticket/delete",
    dependencies=[Depends(require_min_role("admin"))],
)
def delete_transaction_ticket(
        tx_id: str,
        service: TransactionServiceDep,
):
    service.delete_ticket(tx_id)

    return RedirectResponse(
        url=f"/transactions/{tx_id}",
        status_code=303
    )

@router.get("/aggregation")
def aggregate(
        request: Request,
        service: TransactionServiceDep,
        start: int | None = None,
        end: int | None = None,
):
    if start is not None and end is not None:
        try:
            sum = int(service.get_sum_on_steps(start, end))

            return templates.TemplateResponse(
                name="aggregations.html",
                request=request,
                context={
                    "sum": sum,
                    "min": service.get_min_step(),
                    "max": service.get_max_step()
                },
            )
        except Exception:
            return templates.TemplateResponse(
                name="aggregations.html",
                request=request,
                context={
                    "min": service.get_min_step(),
                    "max": service.get_max_step()
                },
            )

    return templates.TemplateResponse(
        name="aggregations.html",
        request=request,
        context={
            "min": service.get_min_step(),
            "max": service.get_max_step()
        },
    )
