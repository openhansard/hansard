from pydantic import BaseModel


class ErrorDetailData(BaseModel):
    error_code: str
    message: str


class ErrorResponse(BaseModel):
    detail: ErrorDetailData
