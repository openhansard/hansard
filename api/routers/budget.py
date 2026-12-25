from fastapi import APIRouter, Depends, Path
from sqlmodel import Session

from database.engine import get_session
from exceptions.base import ErrorCode
from schemas.budget import GetAllBudgetsResponse, GetBudgetResponse
from services import budget as budget_service
from utils.api_docs_text import GET_BUDGET_DESCRIPTION, LIST_BUDGETS_DESCRIPTION
from utils.api_example import EXAMPLE_FINANCIAL_YEAR, get_example_extra
from utils.error_responses import get_error_responses
from validators.request_limits import MAX_INTEGER_COLUMN_VALUE

router = APIRouter(prefix="/budgets", tags=["budgets"])


@router.get(
    "",
    status_code=200,
    operation_id="listBudgets",
    summary="List the years with a Budget",
    description=LIST_BUDGETS_DESCRIPTION,
)
def get_all_budgets(session: Session = Depends(get_session)) -> GetAllBudgetsResponse:
    return budget_service.get_all_budgets(session)


@router.get(
    "/{financial_year}",
    status_code=200,
    operation_id="getBudget",
    summary="Get one year's Budget",
    description=GET_BUDGET_DESCRIPTION,
    responses=get_error_responses(ErrorCode.BUDGET_NOT_FOUND),
)
def get_budget(
    financial_year: int = Path(
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
        json_schema_extra=get_example_extra(EXAMPLE_FINANCIAL_YEAR),
    ),
    session: Session = Depends(get_session),
) -> GetBudgetResponse:
    return budget_service.get_budget(financial_year, session)
