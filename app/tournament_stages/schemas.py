from uuid import UUID

from pydantic import (
    AwareDatetime,
    ConfigDict,
    Field,
    NonNegativeFloat,
    NonNegativeInt,
    model_validator,
)

from app.cars.enums import CarGroup
from app.core.schemas.base import (
    BaseDTO,
    IDMixin,
    NonEmptyString,
    TimestampMixin,
    UniqueList,
)
from app.manufacturers.enums import Country, Region


def _check_region_or_country(region: Region | None, country: Country | None) -> None:
    if region is not None and country is not None:
        raise ValueError("Only one of allowed_region and allowed_country can be set")


class TournamentStageCoreDTO(BaseDTO):
    """Fields an organizer sets when creating a stage and may edit later.

    `tournament_id` comes from the path. An unset restriction means "not
    restricted": null region / country, an empty group list, 0 for the limits.
    """

    starts_at: AwareDatetime
    title: NonEmptyString | None = None
    description_md: NonEmptyString | None = None

    allowed_region: Region | None = None
    allowed_country: Country | None = None
    allowed_groups: UniqueList[CarGroup] = Field(default_factory=list)
    max_pp: NonNegativeFloat = 0
    max_hp_power: NonNegativeInt = 0
    min_weight: NonNegativeInt = 0

    @model_validator(mode="after")
    def _check_consistency(self) -> "TournamentStageCoreDTO":
        _check_region_or_country(self.allowed_region, self.allowed_country)
        return self


class TournamentStageCreateDTO(TournamentStageCoreDTO):
    """One item of a bulk create. A stage is added to a draft or published tournament."""

    model_config = ConfigDict(extra="forbid")


class TournamentStagesBulkCreateDTO(BaseDTO):
    model_config = ConfigDict(extra="forbid")

    items: list[TournamentStageCreateDTO] = Field(min_length=1)


class TournamentStageInsertDTO(TournamentStageCreateDTO):
    """What the repository inserts: a bulk item plus the tournament from the path."""

    tournament_id: UUID


class TournamentStagePublicDTO(IDMixin, TimestampMixin, TournamentStageCoreDTO):
    tournament_id: UUID


class TournamentStageUpdateDTO(BaseDTO):
    """Partial update. `tournament_id` is immutable.

    Fields that are nullable in the table (`title`, `description_md`,
    `allowed_region`, `allowed_country`) accept an explicit null, all others do
    not. `allowed_groups` replaces the whole list, and an empty list clears it.

    `allowed_region` and `allowed_country` are an atomic pair: a body that
    carries one must carry both, so that switching from a region to a country
    (`{"allowed_region": null, "allowed_country": "de"}`) never leaves both set.
    """

    model_config = ConfigDict(extra="forbid")

    starts_at: AwareDatetime | None = None
    title: NonEmptyString | None = None
    description_md: NonEmptyString | None = None

    allowed_region: Region | None = None
    allowed_country: Country | None = None
    allowed_groups: UniqueList[CarGroup] | None = None
    max_pp: NonNegativeFloat | None = None
    max_hp_power: NonNegativeInt | None = None
    min_weight: NonNegativeInt | None = None

    @model_validator(mode="after")
    def _validate_patch(self) -> "TournamentStageUpdateDTO":
        nullable = {
            "title",
            "description_md",
            "allowed_region",
            "allowed_country",
        }
        sent = self.model_fields_set

        for name in sent - nullable:
            if getattr(self, name) is None:
                raise ValueError(f"{name} cannot be null")

        if ("allowed_region" in sent) != ("allowed_country" in sent):
            raise ValueError("allowed_region and allowed_country must be sent together")
        _check_region_or_country(self.allowed_region, self.allowed_country)

        return self


class TournamentStageBulkUpdateItemDTO(TournamentStageUpdateDTO):
    id: UUID


class TournamentStagesBulkUpdateDTO(BaseDTO):
    """Only the sent fields of each item are applied.

    A reorder is items like `{"id": ..., "starts_at": ...}`, an edit is
    `{"id": ..., "title": ...}`, and one item may carry both. All items are
    applied in one transaction, so stages can swap their start times.
    """

    model_config = ConfigDict(extra="forbid")

    items: list[TournamentStageBulkUpdateItemDTO] = Field(min_length=1)

    @model_validator(mode="after")
    def _check_unique(self) -> "TournamentStagesBulkUpdateDTO":
        ids = [item.id for item in self.items]
        if len(set(ids)) != len(ids):
            raise ValueError("id must not repeat within one request")

        starts = [item.starts_at for item in self.items if item.starts_at is not None]
        if len(set(starts)) != len(starts):
            raise ValueError("starts_at must not repeat within one request")

        return self
