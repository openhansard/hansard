import re
from typing import Optional

from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session

from database.engine import engine
from services import person as person_service
from utils.site_address import QUERY_SEPARATOR, URL_SEPARATOR

_PERSON_PATH = re.compile(r"^/people/(\d+)(?:-[^/]*)?$")
_NO_QUERY = ""


def _get_person_path_of_old_id(old_person_id_text: str) -> Optional[str]:
    try:
        with Session(engine) as session:
            return person_service.get_person_path_of_old_id(
                int(old_person_id_text), session
            )
    except SQLAlchemyError:
        return None
    except ValueError:
        return None


def get_old_person_address_url(path: str, query: str) -> Optional[str]:
    person_match = _PERSON_PATH.match(path.rstrip(URL_SEPARATOR))
    if person_match is None:
        return None
    person_path = _get_person_path_of_old_id(person_match.group(1))
    if person_path is None:
        return None
    if query == _NO_QUERY:
        return person_path
    return person_path + QUERY_SEPARATOR + query
