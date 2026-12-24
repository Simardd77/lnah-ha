"""Constants for the LNAH integration."""

from __future__ import annotations

DOMAIN = "lnah"
VERSION = "1.3.0"
FRONTEND_URL = "/lnah_static"

BASE_URL = "https://www.lnah.com/fr/stats"
SCHEDULE_URL = f"{BASE_URL}/horaire.html"
STANDINGS_URL = f"{BASE_URL}/classement.html"
PLAYERS_URL = f"{BASE_URL}/classement_joueur.html"
GOALIES_URL = f"{BASE_URL}/classement_gardien.html"
STARS_URL = f"{BASE_URL}/index.html"
SUSPENSIONS_URL = f"{BASE_URL}/suspension.html"
TRANSACTIONS_URL = f"{BASE_URL}/transactions.html"
PROTECTED_URL = f"{BASE_URL}/joueurs_proteges.html"
TEAM_PROFILE_URL = f"{BASE_URL}/dossier_equipe.html"
# Identifies the integration to the league's server.
USER_AGENT = (
    "lnah-ha (Home Assistant integration; https://github.com/Simardd77/lnah-ha)"
)

CONF_TEAM_ID = "team_id"
CONF_TEAM_NAME = "team_name"
CONF_FEED_SECRET = "feed_secret"

ICS_URL_PREFIX = f"/api/{DOMAIN}/ics"
CONTENT_TYPE_ICS = "text/calendar"

WAKE_INTERVAL = 15 * 60  # seconds between checks; most of them make no request
DAILY_INTERVAL = 24 * 3600  # seconds, when no game is close
ACTIVE_BEFORE = 1 * 3600  # read every 15 min from 1 h before a game...
ACTIVE_AFTER = 4 * 3600  # ...until 4 h after it started
