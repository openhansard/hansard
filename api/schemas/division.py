from datetime import date
from typing import Optional

from pydantic import BaseModel, Field

from enums import (
    DivisionCountSource,
    DivisionListStatus,
    DivisionQuestionSource,
    DivisionVoteChoice,
    DivisionVoteListSource,
    MinutesDivisionPairing,
)
from utils.api_docs_text import (
    DIVISION_IS_NAMES_LISTED_DESCRIPTION,
    DIVISION_IS_SAME_VOTES_AS_SECOND_READING_DESCRIPTION,
    DIVISION_LABEL_DESCRIPTION,
)


class DivisionQuestionData(BaseModel):
    text: str
    source: DivisionQuestionSource
    referred_text: Optional[str]


class DivisionData(BaseModel):
    id: int
    sitting_date: date
    parliament_number: int
    report_slug: Optional[str]
    report_title: Optional[str]
    report_type: Optional[str]
    division_number: Optional[int]
    speech_ordinal: Optional[int]
    count_source: DivisionCountSource
    printed_counts: str
    ayes: Optional[int]
    noes: Optional[int]
    abstentions: Optional[int]
    absent: Optional[int]
    paired: Optional[int]
    list_status: DivisionListStatus
    question: Optional[DivisionQuestionData]
    label: str = Field(description=DIVISION_LABEL_DESCRIPTION)
    is_names_listed: bool = Field(description=DIVISION_IS_NAMES_LISTED_DESCRIPTION)
    is_same_votes_as_second_reading: bool = Field(
        description=DIVISION_IS_SAME_VOTES_AS_SECOND_READING_DESCRIPTION
    )


class GetAllDivisionsResponse(BaseModel):
    divisions: list[DivisionData]
    page: int
    page_size: int
    has_next_page: bool
    total_count: int


class DivisionVoteData(BaseModel):
    printed_name: str
    vote_choice: DivisionVoteChoice
    list_source: DivisionVoteListSource
    membership_id: Optional[int]
    person_id: Optional[int]
    person_slug: Optional[str]
    person_name: Optional[str]
    constituency: str
    party: Optional[str]
    is_party_uncertain: bool


class DivisionPartyCountData(BaseModel):
    list_source: DivisionVoteListSource
    vote_choice: DivisionVoteChoice
    party: Optional[str]
    member_count: int
    uncertain_member_count: int


class DivisionMinutesData(BaseModel):
    sitting_date: date
    printed_counts: str
    printed_label: Optional[str]
    file_url: Optional[str]
    pairing: MinutesDivisionPairing
    list_status: DivisionListStatus
    printed_list: Optional[str]


class GetDivisionResponse(BaseModel):
    id: int
    sitting_date: date
    parliament_number: int
    report_slug: Optional[str]
    report_title: Optional[str]
    report_type: Optional[str]
    division_number: Optional[int]
    speech_ordinal: Optional[int]
    count_source: DivisionCountSource
    printed_counts: str
    ayes: Optional[int]
    noes: Optional[int]
    abstentions: Optional[int]
    absent: Optional[int]
    paired: Optional[int]
    list_status: DivisionListStatus
    question: Optional[DivisionQuestionData]
    label: str = Field(description=DIVISION_LABEL_DESCRIPTION)
    is_names_listed: bool = Field(description=DIVISION_IS_NAMES_LISTED_DESCRIPTION)
    is_same_votes_as_second_reading: bool = Field(
        description=DIVISION_IS_SAME_VOTES_AS_SECOND_READING_DESCRIPTION
    )
    printed_list: Optional[str]
    votes: list[DivisionVoteData]
    party_counts: list[DivisionPartyCountData]
    minutes: Optional[DivisionMinutesData]


class PersonDivisionData(BaseModel):
    division: DivisionData
    vote_choice: DivisionVoteChoice


class GetPersonDivisionsResponse(BaseModel):
    divisions: list[PersonDivisionData]
