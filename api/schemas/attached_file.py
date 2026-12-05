from datetime import date
from typing import Optional

from pydantic import BaseModel

from enums import AttachedFileKind


class AttachedFileData(BaseModel):
    kind: AttachedFileKind
    printed_title: str
    file_name: str
    section_type: Optional[str]


class AttachedFilePointerData(BaseModel):
    ordinal: int
    printed_text: str
    url: Optional[str]
    failed_check_date: Optional[date]
    speech_ordinal: Optional[int]
    file: Optional[AttachedFileData]


class GetReportAttachedFilesResponse(BaseModel):
    pointers: list[AttachedFilePointerData]


class SittingAttachedFilePointerData(BaseModel):
    report_slug: str
    report_title: str
    ordinal: int
    printed_text: str
    url: Optional[str]
    failed_check_date: Optional[date]
    speech_ordinal: Optional[int]


class SittingAttachedFileData(BaseModel):
    kind: AttachedFileKind
    printed_title: str
    file_name: str
    section_type: Optional[str]
    url: Optional[str]
    failed_check_date: Optional[date]
    pointers: list[SittingAttachedFilePointerData]


class GetSittingAttachedFilesResponse(BaseModel):
    files: list[SittingAttachedFileData]
    unlisted_pointers: list[SittingAttachedFilePointerData]
