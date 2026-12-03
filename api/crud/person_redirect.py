from typing import Optional

from sqlmodel import Session

from database.person_redirect import PersonRedirect


class CRUDPersonRedirect:
    def __init__(self, session: Session):
        self.session = session

    def get(self, old_person_id: int) -> Optional[PersonRedirect]:
        return self.session.get(PersonRedirect, old_person_id)
