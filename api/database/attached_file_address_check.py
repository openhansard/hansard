from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime
from sqlalchemy.dialects.postgresql import ENUM
from sqlmodel import Field, SQLModel

from enums import AttachedFileAddressFinding


class AttachedFileAddressCheck(SQLModel, table=True):
    __tablename__ = "attached_file_address_check"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    download_value: str
    checked_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False)
    )
    status_code: Optional[int] = None
    content_type: Optional[str] = None
    content_disposition: Optional[str] = None
    is_body_empty: bool
    finding: AttachedFileAddressFinding = Field(
        sa_type=ENUM(
            AttachedFileAddressFinding,
            name="attachedfileaddressfinding",
            create_type=False,
        )
    )
