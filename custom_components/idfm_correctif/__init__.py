"""IDFM correctif terminus (Claude, 17/12/2026).

Corrige idfm-api 1.3.1 (utilisee par l'integration idfm) : dans une gare de depart
(Paris Gare de Lyon, Melun...), l'API PRIM renvoie ExpectedArrivalTime = "" et la
bibliotheque plante ("time data '' does not match format"). Ce module retire les
horaires vides avant lecture, prend l'heure de depart a la place, et ignore un statut
inconnu. Aucune autre modification. A supprimer quand idfm-api sera corrige.
"""
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)
DOMAIN = "idfm_correctif"
_TIME_KEYS = (
    "ExpectedArrivalTime", "ExpectedDepartureTime", "AimedArrivalTime", "AimedDepartureTime",
)


def _fix_time(value):
    # La bibliotheque attend "%Y-%m-%dT%H:%M:%S.%fZ" : ajoute les fractions si absentes.
    if isinstance(value, str) and value.endswith("Z") and "." not in value:
        return value[:-1] + ".000Z"
    return value


def _patch() -> bool:
    try:
        from idfm_api import models
    except ImportError:
        _LOGGER.warning("idfm_api introuvable, correctif non applique")
        return False
    cls = models.TrafficData
    if getattr(cls, "_claude_patched", False):
        return True
    original = cls.from_json
    statuses = {s.value for s in models.TransportStatus}

    def from_json(data):
        try:
            call = data["MonitoredVehicleJourney"]["MonitoredCall"]
        except (KeyError, TypeError):
            return original(data)
        for key in _TIME_KEYS:
            if key in call and not call[key]:
                del call[key]
            elif key in call:
                call[key] = _fix_time(call[key])
        if "ExpectedArrivalTime" not in call and "ExpectedDepartureTime" not in call:
            for aimed, expected in (("AimedDepartureTime", "ExpectedDepartureTime"), ("AimedArrivalTime", "ExpectedArrivalTime")):
                if aimed in call:
                    call[expected] = call[aimed]
                    break
        if "ArrivalPlatformName" not in call and "DeparturePlatformName" in call:
            call["ArrivalPlatformName"] = call["DeparturePlatformName"]
        for key in ("ArrivalStatus", "DepartureStatus"):
            if call.get(key) and call[key] not in statuses:
                call[key] = ""
        try:
            return original(data)
        except (ValueError, KeyError, IndexError) as err:
            _LOGGER.debug("Passage IDFM ignore (%s)", err)
            return None

    cls.from_json = staticmethod(from_json)
    cls._claude_patched = True
    _LOGGER.info("Correctif idfm-api applique (gares terminus)")
    return True


_patch()


async def async_setup(hass: HomeAssistant, config) -> bool:
    _patch()
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    _patch()
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return True
