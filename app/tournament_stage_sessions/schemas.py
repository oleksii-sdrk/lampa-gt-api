from typing import Annotated
from uuid import UUID

from pydantic import (
    ConfigDict,
    Field,
    NonNegativeInt,
    PositiveInt,
    model_validator,
)

from app.core.schemas.base import (
    BaseDTO,
    BasePatchDTO,
    IDMixin,
    TimestampMixin,
    UniqueList,
)
from app.tournament_stage_sessions.enums import (
    DurationKind,
    PenaltyKind,
    StartType,
    TyreClass,
    TyreCompound,
)
from app.track_layouts.enums import TimeAtStart

type TyreCompoundList = UniqueList[TyreCompound]


def _check_qualifier_is_timed(
    is_qualifier: bool, duration_kind: DurationKind
) -> None:
    if is_qualifier and duration_kind != DurationKind.MINUTE:
        raise ValueError(
            "A qualifying session must be timed (duration_kind=minute)"
        )


def _check_required_within_allowed(
    required: list[TyreCompound], allowed: list[TyreCompound]
) -> None:
    if not set(required) <= set(allowed):
        raise ValueError("Required tyre compounds must be allowed")


def _check_refuel_pairing(
    fuel_consumption_rate: int | None, refuel_speed: int | None
) -> None:
    if (fuel_consumption_rate is None) != (refuel_speed is None):
        raise ValueError(
            "refuel_speed must be set if and only if fuel_consumption_rate is set"
        )


class TournamentStageSessionCoreDTO(BaseDTO):
    """Fields an organizer sets when creating a session and may edit later.

    `stage_id` comes from the path.
    """

    session_order: PositiveInt
    is_qualifier: bool = False

    track_layout_id: UUID
    # Fixes the car for this session; null leaves the choice to the pilot.
    required_car_id: UUID | None = None

    duration_kind: DurationKind
    duration_value: PositiveInt

    tyre_class: TyreClass
    allowed_tyre_compounds: Annotated[TyreCompoundList, Field(min_length=1)]
    required_tyre_compounds: TyreCompoundList = Field(default_factory=list)
    min_pit_stops: NonNegativeInt = 0

    # None means fuel is not consumed; refuel_speed is then None as well.
    fuel_consumption_rate: PositiveInt | None
    tyre_wear_rate: PositiveInt
    time_progression_rate: PositiveInt
    refuel_speed: PositiveInt | None = None

    start_type: StartType | None = None
    start_fuel: PositiveInt | None = None
    time_at_start: TimeAtStart

    wall_collision_penalty: PenaltyKind = PenaltyKind.OFF
    track_limits_penalty: PenaltyKind = PenaltyKind.WEAK
    opponent_collision_penalty: PenaltyKind = PenaltyKind.OFF
    pitlane_penalty: bool = True
    flag_rules: bool = True

    @model_validator(mode="after")
    def _check_consistency(self) -> TournamentStageSessionCoreDTO:
        _check_qualifier_is_timed(self.is_qualifier, self.duration_kind)
        _check_required_within_allowed(
            self.required_tyre_compounds, self.allowed_tyre_compounds
        )
        _check_refuel_pairing(self.fuel_consumption_rate, self.refuel_speed)
        return self


class TournamentStageSessionCreateDTO(TournamentStageSessionCoreDTO):
    """One item of a bulk create, as sent by the client."""

    model_config = ConfigDict(extra="forbid")


class TournamentStageSessionsBulkCreateDTO(BaseDTO):
    """Sessions are created in one transaction, even if there is only one."""

    model_config = ConfigDict(extra="forbid")

    items: list[TournamentStageSessionCreateDTO] = Field(min_length=1)

    @model_validator(mode="after")
    def _check_unique_orders(self) -> TournamentStageSessionsBulkCreateDTO:
        orders = [item.session_order for item in self.items]
        if len(set(orders)) != len(orders):
            raise ValueError(
                "session_order must not repeat within one request"
            )
        return self


class TournamentStageSessionInsertDTO(TournamentStageSessionCreateDTO):
    """What the repository inserts: a bulk item plus the stage from the path."""

    stage_id: UUID


class TournamentStageSessionReadDTO(
    IDMixin, TimestampMixin, TournamentStageSessionCoreDTO
):
    stage_id: UUID


class TournamentStageSessionUpdateDTO(BasePatchDTO):
    """Partial update. `stage_id` is immutable.

    Fields that are nullable in the table (`required_car_id`,
    `fuel_consumption_rate`, `refuel_speed`, `start_type`, `start_fuel`) accept
    an explicit null, all others do not.

    Some rules relate two fields. A partial body cannot be checked against
    values it does not carry, so each such pair is atomic: a PATCH that touches
    one field of a pair must send both, and the pair is validated as a whole.
    """

    model_config = ConfigDict(extra="forbid")
    nullable_fields = frozenset(
        {
            "required_car_id",
            "fuel_consumption_rate",
            "refuel_speed",
            "start_type",
            "start_fuel",
        }
    )

    session_order: PositiveInt | None = None
    is_qualifier: bool | None = None
    track_layout_id: UUID | None = None
    required_car_id: UUID | None = None
    duration_kind: DurationKind | None = None
    duration_value: PositiveInt | None = None
    tyre_class: TyreClass | None = None
    allowed_tyre_compounds: (
        Annotated[TyreCompoundList, Field(min_length=1)] | None
    ) = None
    required_tyre_compounds: TyreCompoundList | None = None
    min_pit_stops: NonNegativeInt | None = None
    fuel_consumption_rate: PositiveInt | None = None
    tyre_wear_rate: PositiveInt | None = None
    time_progression_rate: PositiveInt | None = None
    refuel_speed: PositiveInt | None = None
    start_type: StartType | None = None
    start_fuel: PositiveInt | None = None
    time_at_start: TimeAtStart | None = None
    wall_collision_penalty: PenaltyKind | None = None
    track_limits_penalty: PenaltyKind | None = None
    opponent_collision_penalty: PenaltyKind | None = None
    pitlane_penalty: bool | None = None
    flag_rules: bool | None = None

    @model_validator(mode="after")
    def _validate_patch(self) -> TournamentStageSessionUpdateDTO:
        sent = self.model_fields_set

        def pair(a: str, b: str) -> bool:
            if (a in sent) != (b in sent):
                raise ValueError(f"{a} and {b} must be sent together")
            return a in sent

        if (
            pair("is_qualifier", "duration_kind")
            and self.is_qualifier is not None
            and self.duration_kind is not None
        ):
            _check_qualifier_is_timed(self.is_qualifier, self.duration_kind)

        if (
            pair("allowed_tyre_compounds", "required_tyre_compounds")
            and self.allowed_tyre_compounds is not None
            and self.required_tyre_compounds is not None
        ):
            _check_required_within_allowed(
                self.required_tyre_compounds, self.allowed_tyre_compounds
            )

        if pair("fuel_consumption_rate", "refuel_speed"):
            _check_refuel_pairing(
                self.fuel_consumption_rate, self.refuel_speed
            )

        return self


class TournamentStageSessionBulkUpdateItemDTO(TournamentStageSessionUpdateDTO):
    id: UUID


class TournamentStageSessionsBulkUpdateDTO(BaseDTO):
    """Only the sent fields of each item are applied.

    A reorder is items like `{"id": ..., "session_order": ...}`, an edit is
    `{"id": ..., "tyre_class": ...}`, and one item may carry both. All items are
    applied in one transaction, so sessions can swap their order.
    """

    model_config = ConfigDict(extra="forbid")

    items: list[TournamentStageSessionBulkUpdateItemDTO] = Field(min_length=1)

    @model_validator(mode="after")
    def _check_unique(self) -> TournamentStageSessionsBulkUpdateDTO:
        ids = [item.id for item in self.items]
        if len(set(ids)) != len(ids):
            raise ValueError("id must not repeat within one request")

        orders = [
            item.session_order
            for item in self.items
            if item.session_order is not None
        ]
        if len(set(orders)) != len(orders):
            raise ValueError(
                "session_order must not repeat within one request"
            )

        return self
