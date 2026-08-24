import uuid
from datetime import UTC, datetime
from enum import StrEnum

from pydantic import EmailStr, model_validator
from sqlalchemy import Column, DateTime, ForeignKey
from sqlmodel import Field, Relationship, SQLModel


def get_datetime_utc() -> datetime:
    return datetime.now(UTC)


# Shared properties
class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    is_active: bool = True
    is_superuser: bool = False
    full_name: str | None = Field(default=None, max_length=255)


# Properties to receive via API on creation
class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserRegister(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


# Properties to receive via API on update, all are optional
class UserUpdate(SQLModel):
    email: EmailStr | None = Field(default=None, max_length=255)
    is_active: bool | None = None
    is_superuser: bool | None = None
    full_name: str | None = Field(default=None, max_length=255)
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserUpdateMe(SQLModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = Field(default=None, max_length=255)


class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


# Database model, database table inferred from class name
class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    items: list[Item] = Relationship(back_populates="owner", cascade_delete=True)
    ownerships: list[Ownership] = Relationship(
        back_populates="owner", cascade_delete=True
    )


# Properties to return via API, id is always required
class UserPublic(UserBase):
    id: uuid.UUID
    created_at: datetime | None = None


class UsersPublic(SQLModel):
    data: list[UserPublic]
    count: int


# Shared properties
class ItemBase(SQLModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=255)


# Properties to receive on item creation
class ItemCreate(ItemBase):
    pass


# Properties to receive on item update
class ItemUpdate(SQLModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=255)


# Database model, database table inferred from class name
class Item(ItemBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    owner_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
    owner: User | None = Relationship(back_populates="items")


# Properties to return via API, id is always required
class ItemPublic(ItemBase):
    id: uuid.UUID
    owner_id: uuid.UUID
    created_at: datetime | None = None


class ItemsPublic(SQLModel):
    data: list[ItemPublic]
    count: int


# Generic message
class Message(SQLModel):
    message: str


# JSON payload containing access token
class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


# Contents of JWT token
class TokenPayload(SQLModel):
    sub: str | None = None


class NewPassword(SQLModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)


##############################################################
# Whatsome specific models
##############################################################
# ------------------- Media Content Models -------------------
class MediaContentType(StrEnum):
    MOVIE = "MOVIE"
    SERIES = "SERIES"
    DOCUMENTARY = "DOCUMENTARY"
    ANIMATION = "ANIMATION"
    SHORT_FILM = "SHORT_FILM"
    OTHER = "OTHER"


# Shared properties
class MediaContentBase(SQLModel):
    title: str = Field(
        min_length=1, max_length=255, description="Title of the media content."
    )
    type: MediaContentType = Field(
        default=MediaContentType.MOVIE, description="Type of media content."
    )


# Properties to receive via API on creation
class MediaContentCreate(MediaContentBase):
    pass


# Properties to receive via API on update, all are optional
class MediaContentUpdate(SQLModel):
    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Title of the media content.",
    )
    type: MediaContentType | None = Field(
        default=None, description="Type of media content."
    )


# Database model, database table inferred from class name
class MediaContent(MediaContentBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    boxsets: list[BoxSet] = Relationship(back_populates="media_content")


# Properties to return via API, id is always required
class MediaContentPublic(MediaContentBase):
    id: uuid.UUID
    created_at: datetime | None = None


class MediaContentsPublic(SQLModel):
    data: list[MediaContentPublic]
    count: int


# ----------------- Physical Storage Models ------------------
class PhysicalStorageFormat(StrEnum):
    VHS = "VHS"
    DVD = "DVD"
    BLURAY = "BLURAY"
    UHD_4K = "UHD_4K"


class Region(StrEnum):
    REGION_NTSC = "NTSC"
    REGION_PAL = "PAL"
    REGION_0 = "0"
    REGION_1 = "1"
    REGION_2 = "2"
    REGION_3 = "3"
    REGION_4 = "4"
    REGION_5 = "5"
    REGION_6 = "6"
    REGION_7 = "7"
    REGION_8 = "8"
    REGION_A = "A"
    REGION_B = "B"
    REGION_C = "C"
    REGION_FREE = "FREE"


VALID_REGION_BY_FORMAT: dict[PhysicalStorageFormat, set[Region]] = {
    PhysicalStorageFormat.VHS: {Region.REGION_NTSC, Region.REGION_PAL},
    PhysicalStorageFormat.DVD: {
        Region.REGION_0,
        Region.REGION_1,
        Region.REGION_2,
        Region.REGION_3,
        Region.REGION_4,
        Region.REGION_5,
        Region.REGION_6,
        Region.REGION_7,
        Region.REGION_8,
        Region.REGION_FREE,
    },
    PhysicalStorageFormat.BLURAY: {
        Region.REGION_A,
        Region.REGION_B,
        Region.REGION_C,
        Region.REGION_FREE,
    },
    PhysicalStorageFormat.UHD_4K: {
        Region.REGION_A,
        Region.REGION_B,
        Region.REGION_C,
        Region.REGION_FREE,
    },
}


# Shared properties
class PhysicalStorageBase(SQLModel):
    title: str = Field(
        min_length=1,
        max_length=255,
        description="Title of the physical storage content.",
    )
    format: PhysicalStorageFormat
    region: Region
    type: MediaContentType = Field(
        default=MediaContentType.MOVIE, description="Type of media content."
    )

    @model_validator(mode="after")
    def validate_format_and_zone(self) -> PhysicalStorageBase:
        allowed_regions: set[Region] = VALID_REGION_BY_FORMAT[self.format]
        if self.region not in allowed_regions:
            raise ValueError(
                f"Region {self.region} is not valid for format {self.format}. Allowed regions: {', '.join(sorted(r.value for r in allowed_regions))}"
            )
        return self


# Properties to receive via API on creation
class PhysicalStorageCreate(PhysicalStorageBase):
    boxset_id: uuid.UUID = Field(
        description="ID of the box set this physical storage belongs to."
    )


# Properties to receive via API on update, all are optional
class PhysicalStorageUpdate(SQLModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    format: PhysicalStorageFormat | None = None
    region: Region | None = None
    type: MediaContentType | None = None

    @model_validator(mode="after")
    def validate_format_and_zone(self) -> PhysicalStorageUpdate:
        if self.format is not None and self.region is not None:
            allowed_regions: set[Region] = VALID_REGION_BY_FORMAT[self.format]
            if self.region not in allowed_regions:
                raise ValueError(
                    f"Region {self.region} is not valid for format {self.format}. Allowed regions: {', '.join(sorted(r.value for r in allowed_regions))}"
                )
        return self


# Database model, database table inferred from class name
class PhysicalStorage(PhysicalStorageBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    boxset_id: uuid.UUID = Field(
        sa_column=Column(
            ForeignKey(column="boxset.id", ondelete="CASCADE"), nullable=False
        ),
        description="ID of the box set this physical storage belongs to.",
    )
    boxset: BoxSet = Relationship(back_populates="physical_storages")


# Properties to return via API, id is always required
class PhysicalStoragePublic(PhysicalStorageBase):
    id: uuid.UUID
    boxset_id: uuid.UUID
    created_at: datetime | None = None


class PhysicalStoragesPublic(SQLModel):
    data: list[PhysicalStoragePublic]
    count: int


# ---------------------- BoxSet Models -----------------------
# Shared properties
class BoxSetBase(SQLModel):
    title: str = Field(
        min_length=1, max_length=255, description="Title of the box set."
    )
    ean: str | None = Field(
        default=None, regex=r"^\d{13}$", description="EAN must be a 13-digit number."
    )
    is_coffret: bool = False
    is_collector_edition: bool = False
    is_steelbook: bool = False


# Properties to receive via API on creation
class BoxSetCreate(BoxSetBase):
    title: str = Field(
        min_length=1, max_length=255, description="Title of the box set."
    )
    movie_id: uuid.UUID = Field(description="ID of the movie this box set contains.")
    physical_storages: list[PhysicalStorageBase] = Field(
        min_length=1, description="At least one physical disc is required."
    )


# Properties to receive via API on update, all are optional
class BoxSetUpdate(SQLModel):
    title: str | None = Field(
        default=None, min_length=1, max_length=255, description="Title of the box set."
    )
    ean: str | None = Field(
        default=None, regex=r"^\d{13}$", description="EAN must be a 13-digit number."
    )
    is_coffret: bool | None = None
    is_collector_edition: bool | None = None
    is_steelbook: bool | None = None


# Database model, database table inferred from class name
class BoxSet(BoxSetBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )

    physical_storages: list[PhysicalStorage] = Relationship(
        back_populates="boxset", cascade_delete=True
    )

    media_content_id: uuid.UUID = Field(foreign_key="mediacontent.id", nullable=False)
    media_content: MediaContent = Relationship(back_populates="boxsets")

    ownerships: list[Ownership] = Relationship(
        back_populates="boxset", cascade_delete=True
    )


# Properties to return via API, id is always required
class BoxSetPublic(BoxSetBase):
    id: uuid.UUID
    created_at: datetime | None = None
    media_content_id: uuid.UUID


class BoxSetsPublic(SQLModel):
    data: list[BoxSetPublic]
    count: int


class BoxSetWithPhysicalStorages(BoxSetPublic):
    physical_storages: list[PhysicalStoragePublic] = []


# ---------------------- Ownership Models -----------------------
# Shared properties
class OwnershipBase(SQLModel):
    pass


# Properties to receive via API on creation
class OwnershipCreate(OwnershipBase):
    boxset_id: uuid.UUID = Field(description="ID of the box set edition being claimed.")


# Properties to receive via API on update, all are optional
class OwnershipUpdate(SQLModel):
    pass


# Database model, database table inferred from class name
class Ownership(OwnershipBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )

    boxset_id: uuid.UUID = Field(
        foreign_key="boxset.id",
        nullable=False,
    )
    boxset: BoxSet = Relationship(back_populates="ownerships")

    owner_id: uuid.UUID = Field(
        sa_column=Column(
            ForeignKey(column="user.id", ondelete="CASCADE"), nullable=False
        )
    )
    owner: User | None = Relationship(back_populates="ownerships")


# Properties to return via API, id is always required
class OwnershipPublic(OwnershipBase):
    id: uuid.UUID
    boxset_id: uuid.UUID
    owner_id: uuid.UUID
    created_at: datetime | None = None


class OwnershipsPublic(SQLModel):
    data: list[OwnershipPublic]
    count: int
