from datetime import date

from pydantic import BaseModel


class ParliamentData(BaseModel):
    parliament_number: int
    sitting_count: int
    report_count: int
    text_report_count: int
    first_sitting_date: date
    last_sitting_date: date


class LegislativeAssemblyData(BaseModel):
    election_year: int
    polling_day: date
    first_sitting_date: date
    last_sitting_date: date
    sitting_count: int
    report_count: int
    text_report_count: int


class GetAllParliamentsResponse(BaseModel):
    parliaments: list[ParliamentData]
    legislative_assemblies: list[LegislativeAssemblyData]
