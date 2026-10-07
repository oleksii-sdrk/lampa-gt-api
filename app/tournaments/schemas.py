from typing import Annotated
from uuid import UUID

from pydantic import ConfigDict, Field, model_validator

from app.core.schemas.base import (
    BaseDTO,
    BasePatchDTO,
    IDMixin,
    NonEmptyString,
    TimestampMixin,
    UniqueList,
)
from app.tournaments.enums import (
    DamageLevel,
    SlipstreamLevel,
    TournamentStatus,
)

type MaxPilots = Annotated[int, Field(gt=0, le=16)]


class TournamentCoreDTO(BaseDTO):
    """Fields an organizer sets when creating a tournament and may edit later.

    `status` and `cancel_reason` change through the update DTO,
    and `organizer_id` is the authenticated user.
    """

    title: NonEmptyString
    community_name: NonEmptyString | None = None
    community_url: NonEmptyString | None = None
    cover_image_url: NonEmptyString | None = None
    max_pilots: MaxPilots = 16

    description_md: NonEmptyString | None = None
    regulation_md: NonEmptyString | None = None

    is_bop_enabled: bool = True
    is_tuning_allowed: bool = False
    is_nitro_allowed: bool = False
    is_swap_allowed: bool = False

    is_abs_allowed: bool = True
    is_tcs_allowed: bool = True
    is_driving_line_allowed: bool = True
    is_asm_allowed: bool = False
    is_countersteer_allowed: bool = False
    is_auto_drive_allowed: bool = False

    damage_level: DamageLevel = DamageLevel.HEAVY
    slipstream_level: SlipstreamLevel = SlipstreamLevel.REALISTIC

    banned_car_ids: UniqueList[UUID] = Field(default_factory=list)


class TournamentCreateDTO(TournamentCoreDTO):
    """A new tournament is always created as a draft, without stages."""

    model_config = ConfigDict(extra="forbid")


class TournamentInsertDTO(TournamentCreateDTO):
    """What the repository inserts: the request body plus the authenticated user."""

    organizer_id: UUID


class TournamentPublicDTO(IDMixin, TimestampMixin, TournamentCoreDTO):
    status: TournamentStatus
    cancel_reason: str | None
    organizer_id: UUID


class TournamentUpdateDTO(BasePatchDTO):
    """Partial update.

    Fields that are nullable in the table accept an explicit null, all others
    do not.

    `status` and `cancel_reason` are one unit: `cancel_reason` is required with
    `status=cancelled`, forbidden with any other status, and cannot be sent
    without `status`. Moving away from `cancelled` clears the reason.
    """

    model_config = ConfigDict(extra="forbid")
    nullable_fields = frozenset(
        {
            "cancel_reason",
            "cover_image_url",
            "description_md",
            "regulation_md",
            "community_name",
            "community_url",
        }
    )

    title: NonEmptyString | None = None
    community_name: NonEmptyString | None = None
    community_url: NonEmptyString | None = None
    cover_image_url: NonEmptyString | None = None
    max_pilots: MaxPilots | None = None

    description_md: NonEmptyString | None = None
    regulation_md: NonEmptyString | None = None

    status: TournamentStatus | None = None
    cancel_reason: NonEmptyString | None = None

    is_tuning_allowed: bool | None = None
    is_nitro_allowed: bool | None = None
    is_swap_allowed: bool | None = None
    is_abs_allowed: bool | None = None
    is_tcs_allowed: bool | None = None
    is_driving_line_allowed: bool | None = None
    is_asm_allowed: bool | None = None
    is_countersteer_allowed: bool | None = None
    is_auto_drive_allowed: bool | None = None
    is_bop_enabled: bool | None = None

    damage_level: DamageLevel | None = None
    slipstream_level: SlipstreamLevel | None = None

    banned_car_ids: UniqueList[UUID] | None = None

    @model_validator(mode="after")
    def _validate_patch(self) -> TournamentUpdateDTO:
        sent = self.model_fields_set

        if "status" not in sent:
            if "cancel_reason" in sent:
                raise ValueError(
                    "cancel_reason must be sent together with status"
                )
            return self

        if self.status == TournamentStatus.CANCELLED:
            if self.cancel_reason is None:
                raise ValueError(
                    "cancel_reason is required for a cancelled tournament"
                )
        elif self.cancel_reason is not None:
            raise ValueError(
                "cancel_reason is allowed only for a cancelled tournament"
            )
        else:
            # Assigning marks the field as set, so the update clears the stored reason.
            self.cancel_reason = None

        return self
