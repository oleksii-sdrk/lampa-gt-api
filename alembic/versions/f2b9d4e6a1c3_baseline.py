"""baseline: the whole schema as of f2b9d4e6a1c3

Revision ID: f2b9d4e6a1c3
Revises:
Create Date: 2026-10-26 18:00:00.000000

Replaces the migration history up to f2b9d4e6a1c3 (which started from tables
made before Alembic, so it could not build an empty database). Generated from
`pg_dump --schema-only` of production at that revision and kept under its id,
so a database already there needs nothing. Grants to anon/authenticated/
service_role are not made here: Supabase's default privileges give them to
every new object. Only the grants the custom access token hook needs are. The
hook itself still has to be enabled in the Supabase dashboard
(Authentication > Hooks).

"""

import textwrap
from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f2b9d4e6a1c3"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# One statement each: asyncpg runs no more than one per call. Indented here
# for reading; dedented before running, so function bodies match production.
UPGRADE = (
    """
    CREATE TYPE public.aspiration AS ENUM (
        'EV (Electric Vehicle)',
        'NA (Naturally Aspirated)',
        'SC (Supercharger)',
        'TC (Turbocharger)',
        'TC + SC'
    );
    """,
    """
    CREATE TYPE public.car_category AS ENUM (
        'road',
        'group',
        'vgt'
    );
    """,
    """
    CREATE TYPE public.car_group AS ENUM (
        '1',
        '2',
        '3',
        '4',
        'B'
    );
    """,
    """
    CREATE TYPE public.damage_level AS ENUM (
        'off',
        'light',
        'heavy'
    );
    """,
    """
    CREATE TYPE public.dealership AS ENUM (
        'used',
        'legendary'
    );
    """,
    """
    CREATE TYPE public.drivetrain AS ENUM (
        'FF',
        'FR',
        'RR',
        'MR',
        '4WD'
    );
    """,
    """
    CREATE TYPE public.duration_kind AS ENUM (
        'lap',
        'minute'
    );
    """,
    """
    CREATE TYPE public.manufacturer_country AS ENUM (
        'at',
        'cn',
        'cz',
        'de',
        'fr',
        'gb',
        'it',
        'jp',
        'kr',
        'se',
        'us'
    );
    """,
    """
    CREATE TYPE public.manufacturer_region AS ENUM (
        'Europe',
        'Asia',
        'America'
    );
    """,
    """
    CREATE TYPE public.penalty_kind AS ENUM (
        'off',
        'weak',
        'strong'
    );
    """,
    """
    CREATE TYPE public.slipstream_level AS ENUM (
        'off',
        'weak',
        'realistic',
        'strong'
    );
    """,
    """
    CREATE TYPE public.start_type AS ENUM (
        'grid',
        'grid_false_start_check',
        'rolling'
    );
    """,
    """
    CREATE TYPE public.status AS ENUM (
        'normal',
        'limited',
        'soldout'
    );
    """,
    """
    CREATE TYPE public.tournament_status AS ENUM (
        'draft',
        'published',
        'completed',
        'cancelled'
    );
    """,
    """
    CREATE TYPE public.tyre_class AS ENUM (
        'comfort',
        'sport',
        'racing'
    );
    """,
    """
    CREATE TYPE public.user_role AS ENUM (
        'USER',
        'ADMIN'
    );
    """,
    """
    CREATE FUNCTION public.create_user_profile() RETURNS trigger
        LANGUAGE plpgsql SECURITY DEFINER
        SET search_path TO ''
        AS $$
            begin
              insert into public.user_profiles (user_id)
              values (new.id)
              on conflict (user_id) do nothing;
              return new;
            end;
            $$;
    """,
    """
    CREATE FUNCTION public.custom_access_token_hook(event jsonb) RETURNS jsonb
        LANGUAGE plpgsql STABLE
        AS $$
            declare
              profile_role text;
            begin
              select role::text into profile_role
              from public.user_profiles
              where user_id = (event->>'user_id')::uuid;

              return jsonb_set(
                event,
                '{claims,user_role}',
                to_jsonb(coalesce(profile_role, 'USER'))
              );
            end;
            $$;
    """,
    """
    CREATE FUNCTION public.delete_user_profile() RETURNS trigger
        LANGUAGE plpgsql SECURITY DEFINER
        SET search_path TO ''
        AS $$
            begin
              delete from public.user_profiles where user_id = old.id;
              return old;
            end;
            $$;
    """,
    """
    CREATE FUNCTION public.revoke_sessions_on_role_change() RETURNS trigger
        LANGUAGE plpgsql SECURITY DEFINER
        SET search_path TO ''
        AS $$
            begin
              delete from auth.sessions where user_id = new.user_id;
              return new;
            end;
            $$;
    """,
    """
    CREATE TABLE public.car_listings (
        dealership public.dealership NOT NULL,
        status public.status NOT NULL,
        estimate_days integer,
        price integer NOT NULL,
        price_in_brands_central integer,
        is_new boolean DEFAULT false NOT NULL,
        last_seen_at timestamp(0) with time zone NOT NULL,
        synced_at timestamp(0) with time zone NOT NULL,
        car_id uuid NOT NULL
    );
    """,
    """
    CREATE TABLE public.cars (
        external_id integer NOT NULL,
        "group" public.car_group,
        drivetrain public.drivetrain,
        model text NOT NULL,
        pp double precision NOT NULL,
        engines integer DEFAULT 1 NOT NULL,
        displacement integer,
        aspiration public.aspiration,
        weight integer,
        length integer,
        width integer,
        height integer,
        created_at timestamp(0) with time zone DEFAULT now() NOT NULL,
        updated_at timestamp(0) with time zone DEFAULT now() NOT NULL,
        price integer,
        id uuid DEFAULT gen_random_uuid() NOT NULL,
        manufacturer_id uuid NOT NULL,
        category public.car_category NOT NULL,
        hp_power integer,
        is_archived boolean DEFAULT false NOT NULL,
        max_torque double precision,
        hp_power_rpm integer,
        max_torque_rpm integer,
        CONSTRAINT ck_cars_group_matches_category CHECK (((category = 'vgt'::public.car_category) OR ((category = 'road'::public.car_category) AND ("group" IS NULL)) OR ((category = 'group'::public.car_category) AND ("group" IS NOT NULL)))),
        CONSTRAINT ck_cars_hp_power_rpm_needs_value CHECK (((hp_power_rpm IS NULL) OR (hp_power IS NOT NULL))),
        CONSTRAINT ck_cars_max_torque_rpm_needs_value CHECK (((max_torque_rpm IS NULL) OR (max_torque IS NOT NULL)))
    );
    """,
    """
    CREATE TABLE public.manufacturers (
        brand text NOT NULL,
        created_at timestamp(0) with time zone DEFAULT now() NOT NULL,
        updated_at timestamp(0) with time zone DEFAULT now() NOT NULL,
        id uuid DEFAULT gen_random_uuid() NOT NULL,
        country public.manufacturer_country NOT NULL,
        region public.manufacturer_region NOT NULL,
        external_id integer NOT NULL
    );
    """,
    """
    CREATE TABLE public.tournament_participants (
        tournament_id uuid NOT NULL,
        user_id uuid NOT NULL,
        created_at timestamp with time zone DEFAULT now() NOT NULL
    );
    """,
    """
    CREATE TABLE public.tournament_stage_participants (
        stage_id uuid NOT NULL,
        tournament_id uuid NOT NULL,
        user_id uuid NOT NULL,
        created_at timestamp with time zone DEFAULT now() NOT NULL
    );
    """,
    """
    CREATE TABLE public.tournament_stage_sessions (
        stage_id uuid NOT NULL,
        session_order integer NOT NULL,
        is_qualifier boolean DEFAULT false NOT NULL,
        track_layout_id uuid NOT NULL,
        required_car_id uuid,
        duration_kind public.duration_kind NOT NULL,
        duration_value integer NOT NULL,
        tyre_class public.tyre_class NOT NULL,
        allowed_tyre_compounds text[] NOT NULL,
        required_tyre_compounds text[] DEFAULT '{}'::text[] NOT NULL,
        min_pit_stops integer DEFAULT 0 NOT NULL,
        fuel_consumption_rate integer,
        tyre_wear_rate integer NOT NULL,
        time_progression_rate integer NOT NULL,
        refuel_speed integer,
        start_type public.start_type,
        start_fuel integer,
        start_time text NOT NULL,
        wall_collision_penalty public.penalty_kind DEFAULT 'off'::public.penalty_kind NOT NULL,
        track_limits_penalty public.penalty_kind DEFAULT 'weak'::public.penalty_kind NOT NULL,
        opponent_collision_penalty public.penalty_kind DEFAULT 'off'::public.penalty_kind NOT NULL,
        pitlane_penalty boolean DEFAULT true NOT NULL,
        flag_rules boolean DEFAULT true NOT NULL,
        created_at timestamp with time zone DEFAULT now() NOT NULL,
        updated_at timestamp with time zone DEFAULT now() NOT NULL,
        id uuid DEFAULT gen_random_uuid() NOT NULL,
        CONSTRAINT ck_tournament_stage_sessions_allowed_tyre_compounds_not_empty CHECK ((cardinality(allowed_tyre_compounds) >= 1)),
        CONSTRAINT ck_tournament_stage_sessions_allowed_tyre_compounds_valid CHECK ((allowed_tyre_compounds <@ ARRAY['soft'::text, 'medium'::text, 'hard'::text])),
        CONSTRAINT ck_tournament_stage_sessions_duration_value_positive CHECK ((duration_value > 0)),
        CONSTRAINT ck_tournament_stage_sessions_fuel_consumption_rate_positive CHECK (((fuel_consumption_rate IS NULL) OR (fuel_consumption_rate > 0))),
        CONSTRAINT ck_tournament_stage_sessions_min_pit_stops_not_negative CHECK ((min_pit_stops >= 0)),
        CONSTRAINT ck_tournament_stage_sessions_qualifier_is_timed CHECK (((NOT is_qualifier) OR (duration_kind = 'minute'::public.duration_kind))),
        CONSTRAINT ck_tournament_stage_sessions_refuel_speed_iff_fuel_consumption CHECK (((fuel_consumption_rate IS NULL) = (refuel_speed IS NULL))),
        CONSTRAINT ck_tournament_stage_sessions_refuel_speed_positive CHECK (((refuel_speed IS NULL) OR (refuel_speed > 0))),
        CONSTRAINT ck_tournament_stage_sessions_required_tyre_compounds_valid CHECK ((required_tyre_compounds <@ ARRAY['soft'::text, 'medium'::text, 'hard'::text])),
        CONSTRAINT ck_tournament_stage_sessions_required_within_allowed_compounds CHECK ((required_tyre_compounds <@ allowed_tyre_compounds)),
        CONSTRAINT ck_tournament_stage_sessions_session_order_positive CHECK ((session_order >= 1)),
        CONSTRAINT ck_tournament_stage_sessions_start_fuel_positive CHECK (((start_fuel IS NULL) OR (start_fuel > 0))),
        CONSTRAINT ck_tournament_stage_sessions_start_time_valid CHECK ((start_time = ANY (ARRAY['Early dawn'::text, 'Dawn'::text, 'Sunrise'::text, 'Early morning'::text, 'Late morning'::text, 'Afternoon'::text, 'Evening'::text, 'Sunset'::text, 'Twilight'::text, 'Night'::text, 'Midnight'::text]))),
        CONSTRAINT ck_tournament_stage_sessions_time_progression_rate_positive CHECK ((time_progression_rate > 0)),
        CONSTRAINT ck_tournament_stage_sessions_tyre_wear_rate_positive CHECK ((tyre_wear_rate > 0))
    );
    """,
    """
    CREATE TABLE public.tournament_stages (
        starts_at timestamp with time zone NOT NULL,
        title text,
        description_md text,
        allowed_region public.manufacturer_region,
        allowed_country public.manufacturer_country,
        allowed_groups text[] DEFAULT '{}'::text[] NOT NULL,
        max_pp double precision DEFAULT 0 NOT NULL,
        max_hp_power integer DEFAULT 0 NOT NULL,
        min_weight integer DEFAULT 0 NOT NULL,
        tournament_id uuid NOT NULL,
        created_at timestamp with time zone DEFAULT now() NOT NULL,
        updated_at timestamp with time zone DEFAULT now() NOT NULL,
        id uuid DEFAULT gen_random_uuid() NOT NULL,
        CONSTRAINT ck_tournament_stages_allowed_groups_valid CHECK ((allowed_groups <@ ARRAY['1'::text, '2'::text, '3'::text, '4'::text, 'B'::text])),
        CONSTRAINT ck_tournament_stages_allowed_region_or_country CHECK (((allowed_region IS NULL) OR (allowed_country IS NULL))),
        CONSTRAINT ck_tournament_stages_max_hp_power_not_negative CHECK ((max_hp_power >= 0)),
        CONSTRAINT ck_tournament_stages_max_pp_not_negative CHECK ((max_pp >= (0)::double precision)),
        CONSTRAINT ck_tournament_stages_min_weight_not_negative CHECK ((min_weight >= 0))
    );
    """,
    """
    CREATE TABLE public.tournaments (
        title text NOT NULL,
        community_name text,
        community_url text,
        cover_image_url text,
        max_pilots integer DEFAULT 16 NOT NULL,
        description_md text,
        regulation_md text,
        is_bop_enabled boolean DEFAULT true NOT NULL,
        is_tuning_allowed boolean DEFAULT false NOT NULL,
        is_nitro_allowed boolean DEFAULT false NOT NULL,
        is_swap_allowed boolean DEFAULT false NOT NULL,
        is_abs_allowed boolean DEFAULT true NOT NULL,
        is_tcs_allowed boolean DEFAULT true NOT NULL,
        is_driving_line_allowed boolean DEFAULT true NOT NULL,
        is_asm_allowed boolean DEFAULT false NOT NULL,
        is_countersteer_allowed boolean DEFAULT false NOT NULL,
        is_auto_drive_allowed boolean DEFAULT false NOT NULL,
        damage_level public.damage_level DEFAULT 'heavy'::public.damage_level NOT NULL,
        slipstream_level public.slipstream_level DEFAULT 'realistic'::public.slipstream_level NOT NULL,
        banned_car_ids uuid[] DEFAULT '{}'::uuid[] NOT NULL,
        status public.tournament_status DEFAULT 'draft'::public.tournament_status NOT NULL,
        cancel_reason text,
        organizer_id uuid NOT NULL,
        created_at timestamp with time zone DEFAULT now() NOT NULL,
        updated_at timestamp with time zone DEFAULT now() NOT NULL,
        id uuid DEFAULT gen_random_uuid() NOT NULL,
        CONSTRAINT ck_tournaments_cancel_reason_iff_cancelled CHECK (((status = 'cancelled'::public.tournament_status) = (cancel_reason IS NOT NULL))),
        CONSTRAINT ck_tournaments_cancel_reason_not_empty CHECK ((char_length(cancel_reason) > 0)),
        CONSTRAINT ck_tournaments_community_name_not_empty CHECK ((char_length(community_name) > 0)),
        CONSTRAINT ck_tournaments_community_url_not_empty CHECK ((char_length(community_url) > 0)),
        CONSTRAINT ck_tournaments_cover_image_url_not_empty CHECK ((char_length(cover_image_url) > 0)),
        CONSTRAINT ck_tournaments_description_md_not_empty CHECK ((char_length(description_md) > 0)),
        CONSTRAINT ck_tournaments_max_pilots_valid CHECK (((max_pilots >= 1) AND (max_pilots <= 16))),
        CONSTRAINT ck_tournaments_regulation_md_not_empty CHECK ((char_length(regulation_md) > 0)),
        CONSTRAINT ck_tournaments_title_not_empty CHECK ((char_length(title) > 0))
    );
    """,
    """
    CREATE TABLE public.track_layouts (
        id uuid DEFAULT gen_random_uuid() NOT NULL,
        track_id uuid NOT NULL,
        name text NOT NULL,
        length_m integer NOT NULL,
        straight_m double precision NOT NULL,
        elevation_gap_m double precision NOT NULL,
        corner_count integer NOT NULL,
        created_at timestamp with time zone DEFAULT now() NOT NULL,
        updated_at timestamp with time zone DEFAULT now() NOT NULL,
        has_rain boolean DEFAULT false NOT NULL,
        has_night boolean DEFAULT false NOT NULL,
        weather_slot_duration integer DEFAULT 0 NOT NULL,
        time_at_start text[] DEFAULT '{}'::text[] NOT NULL,
        is_archived boolean DEFAULT false NOT NULL,
        CONSTRAINT ck_track_layouts_corner_count_positive CHECK ((corner_count > 0)),
        CONSTRAINT ck_track_layouts_elevation_gap_m_not_negative CHECK ((elevation_gap_m >= (0)::double precision)),
        CONSTRAINT ck_track_layouts_length_m_positive CHECK ((length_m > 0)),
        CONSTRAINT ck_track_layouts_name_not_blank CHECK ((char_length(btrim(name)) > 0)),
        CONSTRAINT ck_track_layouts_straight_m_positive CHECK ((straight_m > (0)::double precision)),
        CONSTRAINT ck_track_layouts_time_at_start_valid CHECK ((time_at_start <@ ARRAY['Early dawn'::text, 'Dawn'::text, 'Sunrise'::text, 'Early morning'::text, 'Late morning'::text, 'Afternoon'::text, 'Evening'::text, 'Sunset'::text, 'Twilight'::text, 'Night'::text, 'Midnight'::text]))
    );
    """,
    """
    CREATE TABLE public.tracks (
        id uuid DEFAULT gen_random_uuid() NOT NULL,
        name text NOT NULL,
        country text NOT NULL,
        thumbnail_url text NOT NULL,
        created_at timestamp with time zone DEFAULT now() NOT NULL,
        updated_at timestamp with time zone DEFAULT now() NOT NULL,
        CONSTRAINT ck_tracks_country_not_blank CHECK ((char_length(btrim(country)) > 0)),
        CONSTRAINT ck_tracks_name_not_blank CHECK ((char_length(btrim(name)) > 0)),
        CONSTRAINT ck_tracks_thumbnail_url_not_blank CHECK ((char_length(btrim(thumbnail_url)) > 0))
    );
    """,
    """
    CREATE TABLE public.user_profiles (
        user_id uuid NOT NULL,
        psn_id text,
        display_name text,
        full_name text,
        location text,
        avatar_url text,
        telegram_slug text,
        youtube_url text,
        role public.user_role DEFAULT 'USER'::public.user_role NOT NULL,
        created_at timestamp with time zone DEFAULT now() NOT NULL,
        updated_at timestamp with time zone DEFAULT now() NOT NULL,
        CONSTRAINT ck_user_profiles_avatar_url_not_blank CHECK ((char_length(btrim(avatar_url)) > 0)),
        CONSTRAINT ck_user_profiles_display_name_not_blank CHECK ((char_length(btrim(display_name)) > 0)),
        CONSTRAINT ck_user_profiles_full_name_not_blank CHECK ((char_length(btrim(full_name)) > 0)),
        CONSTRAINT ck_user_profiles_location_not_blank CHECK ((char_length(btrim(location)) > 0)),
        CONSTRAINT ck_user_profiles_psn_id_not_blank CHECK ((char_length(btrim(psn_id)) > 0)),
        CONSTRAINT ck_user_profiles_telegram_slug_not_blank CHECK ((char_length(btrim(telegram_slug)) > 0)),
        CONSTRAINT ck_user_profiles_youtube_url_not_blank CHECK ((char_length(btrim(youtube_url)) > 0))
    );
    """,
    """
    ALTER TABLE ONLY public.car_listings
        ADD CONSTRAINT car_listings_pkey PRIMARY KEY (car_id);
    """,
    """
    ALTER TABLE ONLY public.cars
        ADD CONSTRAINT cars_external_id_key UNIQUE (external_id);
    """,
    """
    ALTER TABLE ONLY public.cars
        ADD CONSTRAINT cars_pkey PRIMARY KEY (id);
    """,
    """
    ALTER TABLE ONLY public.manufacturers
        ADD CONSTRAINT manufacturers_brand_key UNIQUE (brand);
    """,
    """
    ALTER TABLE ONLY public.manufacturers
        ADD CONSTRAINT manufacturers_external_id_key UNIQUE (external_id);
    """,
    """
    ALTER TABLE ONLY public.manufacturers
        ADD CONSTRAINT manufacturers_pkey PRIMARY KEY (id);
    """,
    """
    ALTER TABLE ONLY public.tournament_participants
        ADD CONSTRAINT pk_tournament_participants PRIMARY KEY (tournament_id, user_id);
    """,
    """
    ALTER TABLE ONLY public.tournament_stage_participants
        ADD CONSTRAINT pk_tournament_stage_participants PRIMARY KEY (stage_id, user_id);
    """,
    """
    ALTER TABLE ONLY public.tournament_stage_sessions
        ADD CONSTRAINT tournament_stage_sessions_pkey PRIMARY KEY (id);
    """,
    """
    ALTER TABLE ONLY public.tournament_stages
        ADD CONSTRAINT tournament_stages_pkey PRIMARY KEY (id);
    """,
    """
    ALTER TABLE ONLY public.tournaments
        ADD CONSTRAINT tournaments_pkey PRIMARY KEY (id);
    """,
    """
    ALTER TABLE ONLY public.track_layouts
        ADD CONSTRAINT track_layouts_pkey PRIMARY KEY (id);
    """,
    """
    ALTER TABLE ONLY public.tracks
        ADD CONSTRAINT tracks_pkey PRIMARY KEY (id);
    """,
    """
    ALTER TABLE ONLY public.tournament_stage_sessions
        ADD CONSTRAINT uq_tournament_stage_sessions_stage_id_session_order UNIQUE (stage_id, session_order) DEFERRABLE;
    """,
    """
    ALTER TABLE ONLY public.tournament_stages
        ADD CONSTRAINT uq_tournament_stages_id_tournament_id UNIQUE (id, tournament_id);
    """,
    """
    ALTER TABLE ONLY public.tournament_stages
        ADD CONSTRAINT uq_tournament_stages_tournament_id_starts_at UNIQUE (tournament_id, starts_at) DEFERRABLE;
    """,
    """
    ALTER TABLE ONLY public.user_profiles
        ADD CONSTRAINT user_profiles_display_name_key UNIQUE (display_name);
    """,
    """
    ALTER TABLE ONLY public.user_profiles
        ADD CONSTRAINT user_profiles_pkey PRIMARY KEY (user_id);
    """,
    """
    ALTER TABLE ONLY public.user_profiles
        ADD CONSTRAINT user_profiles_telegram_slug_key UNIQUE (telegram_slug);
    """,
    """
    ALTER TABLE ONLY public.user_profiles
        ADD CONSTRAINT user_profiles_youtube_url_key UNIQUE (youtube_url);
    """,
    """
    CREATE INDEX ix_cars_aspiration ON public.cars USING btree (aspiration);
    """,
    """
    CREATE INDEX ix_cars_category ON public.cars USING btree (category);
    """,
    """
    CREATE INDEX ix_cars_drivetrain ON public.cars USING btree (drivetrain);
    """,
    """
    CREATE INDEX ix_cars_group ON public.cars USING btree ("group");
    """,
    """
    CREATE INDEX ix_manufacturers_country ON public.manufacturers USING btree (country);
    """,
    """
    CREATE INDEX ix_manufacturers_region ON public.manufacturers USING btree (region);
    """,
    """
    CREATE INDEX ix_tournament_participants_user_id ON public.tournament_participants USING btree (user_id);
    """,
    """
    CREATE INDEX ix_tournament_stage_participants_tournament_id_user_id ON public.tournament_stage_participants USING btree (tournament_id, user_id);
    """,
    """
    CREATE INDEX ix_tournament_stage_sessions_required_car_id ON public.tournament_stage_sessions USING btree (required_car_id);
    """,
    """
    CREATE INDEX ix_tournament_stage_sessions_stage_id ON public.tournament_stage_sessions USING btree (stage_id);
    """,
    """
    CREATE INDEX ix_tournament_stage_sessions_track_layout_id ON public.tournament_stage_sessions USING btree (track_layout_id);
    """,
    """
    CREATE INDEX ix_tournament_stages_tournament_id ON public.tournament_stages USING btree (tournament_id);
    """,
    """
    CREATE INDEX ix_tournaments_organizer_id ON public.tournaments USING btree (organizer_id);
    """,
    """
    CREATE INDEX ix_tournaments_status ON public.tournaments USING btree (status);
    """,
    """
    CREATE INDEX ix_track_layouts_track_id ON public.track_layouts USING btree (track_id);
    """,
    """
    CREATE INDEX ix_tracks_country ON public.tracks USING btree (country);
    """,
    """
    CREATE UNIQUE INDEX ix_user_profiles_psn_id ON public.user_profiles USING btree (psn_id);
    """,
    """
    CREATE TRIGGER on_user_profile_role_changed AFTER UPDATE OF role ON public.user_profiles FOR EACH ROW WHEN ((old.role IS DISTINCT FROM new.role)) EXECUTE FUNCTION public.revoke_sessions_on_role_change();
    """,
    """
    ALTER TABLE ONLY public.car_listings
        ADD CONSTRAINT car_listings_car_id_cars_id_fk FOREIGN KEY (car_id) REFERENCES public.cars(id) ON DELETE CASCADE;
    """,
    """
    ALTER TABLE ONLY public.cars
        ADD CONSTRAINT cars_manufacturer_id_manufacturers_id_fk FOREIGN KEY (manufacturer_id) REFERENCES public.manufacturers(id) ON DELETE CASCADE;
    """,
    """
    ALTER TABLE ONLY public.tournament_stage_participants
        ADD CONSTRAINT fk_tournament_stage_participants_registration FOREIGN KEY (tournament_id, user_id) REFERENCES public.tournament_participants(tournament_id, user_id) ON DELETE CASCADE;
    """,
    """
    ALTER TABLE ONLY public.tournament_stage_participants
        ADD CONSTRAINT fk_tournament_stage_participants_stage FOREIGN KEY (stage_id, tournament_id) REFERENCES public.tournament_stages(id, tournament_id) ON DELETE CASCADE;
    """,
    """
    ALTER TABLE ONLY public.tournament_participants
        ADD CONSTRAINT tournament_participants_tournament_id_fkey FOREIGN KEY (tournament_id) REFERENCES public.tournaments(id) ON DELETE CASCADE;
    """,
    """
    ALTER TABLE ONLY public.tournament_participants
        ADD CONSTRAINT tournament_participants_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.user_profiles(user_id) ON DELETE CASCADE;
    """,
    """
    ALTER TABLE ONLY public.tournament_stage_sessions
        ADD CONSTRAINT tournament_stage_sessions_required_car_id_fkey FOREIGN KEY (required_car_id) REFERENCES public.cars(id) ON DELETE RESTRICT;
    """,
    """
    ALTER TABLE ONLY public.tournament_stage_sessions
        ADD CONSTRAINT tournament_stage_sessions_stage_id_fkey FOREIGN KEY (stage_id) REFERENCES public.tournament_stages(id) ON DELETE CASCADE;
    """,
    """
    ALTER TABLE ONLY public.tournament_stage_sessions
        ADD CONSTRAINT tournament_stage_sessions_track_layout_id_fkey FOREIGN KEY (track_layout_id) REFERENCES public.track_layouts(id) ON DELETE RESTRICT;
    """,
    """
    ALTER TABLE ONLY public.tournament_stages
        ADD CONSTRAINT tournament_stages_tournament_id_fkey FOREIGN KEY (tournament_id) REFERENCES public.tournaments(id) ON DELETE CASCADE;
    """,
    """
    ALTER TABLE ONLY public.tournaments
        ADD CONSTRAINT tournaments_organizer_id_fkey FOREIGN KEY (organizer_id) REFERENCES public.user_profiles(user_id) ON DELETE RESTRICT;
    """,
    """
    ALTER TABLE ONLY public.track_layouts
        ADD CONSTRAINT track_layouts_track_id_tracks_id_fk FOREIGN KEY (track_id) REFERENCES public.tracks(id) ON DELETE CASCADE;
    """,
    """
    GRANT USAGE ON SCHEMA public TO supabase_auth_admin;
    """,
    """
    GRANT SELECT ON TABLE public.user_profiles TO supabase_auth_admin;
    """,
    """
    REVOKE EXECUTE ON FUNCTION public.custom_access_token_hook(jsonb) FROM authenticated, anon, public;
    """,
    """
    GRANT EXECUTE ON FUNCTION public.custom_access_token_hook(jsonb) TO supabase_auth_admin;
    """,
    """
    CREATE TRIGGER on_auth_user_created AFTER INSERT ON auth.users FOR EACH ROW EXECUTE FUNCTION public.create_user_profile();
    """,
    """
    CREATE TRIGGER on_auth_user_deleted AFTER DELETE ON auth.users FOR EACH ROW EXECUTE FUNCTION public.delete_user_profile();
    """,
)

TABLES = ('car_listings', 'cars', 'manufacturers', 'tournament_participants', 'tournament_stage_participants', 'tournament_stage_sessions', 'tournament_stages', 'tournaments', 'track_layouts', 'tracks', 'user_profiles')
FUNCTIONS = ('public.create_user_profile()', 'public.custom_access_token_hook(jsonb)', 'public.delete_user_profile()', 'public.revoke_sessions_on_role_change()')
TYPES = ('aspiration', 'car_category', 'car_group', 'damage_level', 'dealership', 'drivetrain', 'duration_kind', 'manufacturer_country', 'manufacturer_region', 'penalty_kind', 'slipstream_level', 'start_type', 'status', 'tournament_status', 'tyre_class', 'user_role')


def upgrade() -> None:
    """Upgrade schema."""
    for statement in UPGRADE:
        op.execute(textwrap.dedent(statement).strip())


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users")
    op.execute("DROP TRIGGER IF EXISTS on_auth_user_deleted ON auth.users")
    for table in TABLES:
        op.execute(f"DROP TABLE IF EXISTS public.{table} CASCADE")
    for function in FUNCTIONS:
        op.execute(f"DROP FUNCTION IF EXISTS {function}")
    for type_ in TYPES:
        op.execute(f"DROP TYPE IF EXISTS public.{type_}")
