from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models.base import Base, CreatedAtMixin

TOURNAMENT_PARTICIPANT_PK = "pk_tournament_participants"
TOURNAMENT_STAGE_PARTICIPANT_PK = "pk_tournament_stage_participants"
TOURNAMENT_STAGE_PARTICIPANT_REGISTRATION_FK = (
    "fk_tournament_stage_participants_registration"
)


class TournamentParticipant(CreatedAtMixin, Base):
    """A user registered for a tournament."""

    __tablename__ = "tournament_participants"
    __table_args__ = (
        sa.PrimaryKeyConstraint(
            "tournament_id", "user_id", name=TOURNAMENT_PARTICIPANT_PK
        ),
    )

    tournament_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey(
            "tournaments.id",
            ondelete="CASCADE",
        ),
    )
    user_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey(
            "user_profiles.user_id",
            ondelete="CASCADE",
        ),
        index=True,  # «мої турніри»: пошук за user_id, PK починається з tournament_id
    )


class TournamentStageParticipant(CreatedAtMixin, Base):
    """A registered user who confirmed participation in a stage."""

    __tablename__ = "tournament_stage_participants"
    __table_args__ = (
        sa.PrimaryKeyConstraint(
            "stage_id", "user_id", name=TOURNAMENT_STAGE_PARTICIPANT_PK
        ),
        # The stage belongs to this tournament.
        sa.ForeignKeyConstraint(
            ["stage_id", "tournament_id"],
            ["tournament_stages.id", "tournament_stages.tournament_id"],
            ondelete="CASCADE",
            name="fk_tournament_stage_participants_stage",
        ),
        # The user is registered for this tournament.
        sa.ForeignKeyConstraint(
            ["tournament_id", "user_id"],
            [
                "tournament_participants.tournament_id",
                "tournament_participants.user_id",
            ],
            ondelete="CASCADE",
            name=TOURNAMENT_STAGE_PARTICIPANT_REGISTRATION_FK,
        ),
        # Cascade from a cancelled registration looks rows up by this pair.
        sa.Index(
            "ix_tournament_stage_participants_tournament_id_user_id",
            "tournament_id",
            "user_id",
        ),
    )

    stage_id: Mapped[UUID]
    tournament_id: Mapped[UUID]
    user_id: Mapped[UUID]
