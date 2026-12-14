from os import environ

SESSION_CONFIGS = [
    dict(
        name="incentive",
        display_name="Principal-agent game: incentive treatment",
        app_sequence=["principal_agent"],
        num_demo_participants=2,
        treatment="incentive",
    ),
    dict(
        name="bonus",
        display_name="Principal-agent game: bonus treatment",
        app_sequence=["principal_agent"],
        num_demo_participants=2,
        treatment="bonus",
    ),
    dict(
        name="flat_wage",
        display_name="Principal-agent game: flat wage treatment",
        app_sequence=["principal_agent"],
        num_demo_participants=2,
        treatment="flat_wage",
    ),
]

# 40 talers = 1 USD
SESSION_CONFIG_DEFAULTS = dict(real_world_currency_per_point=0.025, participation_fee=0.00, doc="")

PARTICIPANT_FIELDS = []
SESSION_FIELDS = []

LANGUAGE_CODE = "en"
REAL_WORLD_CURRENCY_CODE = "USD"
USE_POINTS = True
POINTS_CUSTOM_NAME = "talers"

ADMIN_USERNAME = "admin"
# Set OTREE_ADMIN_PASSWORD and OTREE_SECRET_KEY as environment variables.
ADMIN_PASSWORD = environ.get("OTREE_ADMIN_PASSWORD")
SECRET_KEY = environ.get("OTREE_SECRET_KEY", "replace-me")

DEMO_PAGE_INTRO_HTML = """ """
