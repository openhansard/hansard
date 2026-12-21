from dataclasses import dataclass
from datetime import date
from typing import Optional

from sqlmodel import Session

from crud.act import CRUDAct
from crud.bill import CRUDBill
from crud.repealed_act_entry import CRUDRepealedActEntry
from exceptions.act import ActNotFoundException
from utils.act_url import (
    get_repealed_act_repeal_date,
    get_repealed_act_sso_code,
    get_repealed_act_sso_url,
)
from utils.repeal_status import get_repeal_status, get_title_without_repeal_status

_IS_BILL_PASSED = True


@dataclass(frozen=True)
class RepealedAct:
    sso_code: str
    title: str
    repeal_status: str
    repeal_date: date
    sso_url: str
    commencement_date: Optional[date]
    commencement_law_number: Optional[str]
    bill_ids: list[int]


# NOTE: an Act off the statute book that the scraper matched to a passed Bill by title (bill.repealed_act_url), so its Bills are ones that share its title, such as those that made or amended it, and seldom the one that repealed it; one whose code is still in act is that Act's page
def get_sso_code_to_repealed_act(session: Session) -> dict[str, RepealedAct]:
    repealed_act_url_to_bill_ids = CRUDBill(
        session
    ).get_repealed_act_url_to_bill_ids_by_is_passed(_IS_BILL_PASSED)
    act_sso_codes = set(CRUDAct(session).get_all_sso_codes())
    sso_code_to_repealed_act: dict[str, RepealedAct] = {}
    for repealed_act_entry in CRUDRepealedActEntry(session).get_all():
        sso_url = get_repealed_act_sso_url(repealed_act_entry.link)
        bill_ids = repealed_act_url_to_bill_ids.get(sso_url)
        if bill_ids is None:
            continue
        sso_code = get_repealed_act_sso_code(repealed_act_entry.link)
        if sso_code in act_sso_codes:
            continue
        sso_code_to_repealed_act[sso_code] = RepealedAct(
            sso_code=sso_code,
            title=get_title_without_repeal_status(repealed_act_entry.printed_title),
            repeal_status=get_repeal_status(repealed_act_entry.printed_title),
            repeal_date=get_repealed_act_repeal_date(repealed_act_entry.link),
            sso_url=sso_url,
            commencement_date=repealed_act_entry.commencement_date,
            commencement_law_number=repealed_act_entry.commencement_law_number,
            bill_ids=bill_ids,
        )
    return sso_code_to_repealed_act


def get_validated_repealed_act(sso_code: str, session: Session) -> RepealedAct:
    repealed_act = get_sso_code_to_repealed_act(session).get(sso_code)
    if repealed_act is None:
        raise ActNotFoundException
    return repealed_act
