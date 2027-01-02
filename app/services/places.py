"""Address suggestions for the venue fields: as a customer types, matching places in South Africa are
offered so they can pick one and pin the exact spot for their guests' maps.

Two providers sit behind one small interface:
  google - Google Places (New) Autocomplete, then Place Details for the pin (GOOGLE_PLACES_API_KEY).
  photon - Photon, a free search over OpenStreetMap data by Komoot. No key; fair use only, so results
           are cached and each customer is rate limited by the route.
Each suggestion is {"id", "name", "address", "label", "lat", "lng"}; with Google the coordinates come
from details(id) once the customer picks one.
"""
from __future__ import annotations

import json
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Optional

from .. import config

# South Africa, Lesotho and Eswatini, with a little room at the edges (west, south, east, north).
SA_BBOX = (16.3, -35.0, 33.0, -22.0)
TIMEOUT = 6
_cache: dict[str, tuple[float, object]] = {}
_cache_lock = threading.Lock()
CACHE_SECONDS = 3600


class PlacesError(Exception):
    pass


def provider() -> str:
    p = (config.PLACES_PROVIDER or "auto").lower()
    if p == "auto":
        return "google" if config.GOOGLE_PLACES_API_KEY else "photon"
    return p if p in ("google", "photon", "off") else "off"


def _cached(key: str, fn):
    now = time.time()
    with _cache_lock:
        hit = _cache.get(key)
        if hit and now - hit[0] < CACHE_SECONDS:
            return hit[1]
    value = fn()
    with _cache_lock:
        if len(_cache) > 2000:
            _cache.clear()
        _cache[key] = (now, value)
    return value


def _get_json(url: str, *, data: Optional[bytes] = None, headers: Optional[dict] = None):
    h = {"Accept": "application/json", "User-Agent": f"{config.BRAND_NAME} venue search ({config.BASE_URL})"}
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h, method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return json.loads(r.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as e:
        raise PlacesError(str(e)) from e


def clean_query(q: str) -> str:
    return " ".join((q or "").split())[:120]


def suggest(q: str, session: str = "") -> list[dict]:
    """Places matching what the customer has typed so far (empty for fewer than 3 letters)."""
    q = clean_query(q)
    which = provider()
    if len(q) < 3 or which == "off":
        return []
    if which == "google":
        return _cached("g:" + q.lower(), lambda: _google_suggest(q, session))
    return _cached("p:" + q.lower(), lambda: _photon_suggest(q))


def details(place_id: str, session: str = "") -> Optional[dict]:
    """The pin for a Google suggestion (Photon suggestions already carry theirs)."""
    if provider() != "google" or not place_id or len(place_id) > 300 or not all(c.isalnum() or c in "-_" for c in place_id):
        return None
    return _cached("gd:" + place_id, lambda: _google_details(place_id, session))


# --- Photon (OpenStreetMap) -------------------------------------------------------------------
def _photon_suggest(q: str) -> list[dict]:
    params = {"q": q, "limit": "7", "lang": "en", "bbox": ",".join(str(x) for x in SA_BBOX)}
    data = _get_json(config.PHOTON_URL.rstrip("/") + "/api/?" + urllib.parse.urlencode(params))
    out, seen = [], set()
    for f in (data or {}).get("features", [])[:7]:
        item = photon_item(f)
        if item and item["label"].lower() not in seen:
            seen.add(item["label"].lower())
            out.append(item)
    return out[:6]


def photon_item(feature: dict) -> Optional[dict]:
    """One Photon (GeoJSON) result as a suggestion: "Oakhaven Wine Estate" / "R44, Stellenbosch, Western Cape"."""
    p = feature.get("properties") or {}
    coords = (feature.get("geometry") or {}).get("coordinates") or []
    if len(coords) != 2:
        return None
    lng, lat = coords
    street = " ".join(x for x in (p.get("housenumber"), p.get("street")) if x)
    town = p.get("city") or p.get("town") or p.get("village") or p.get("district") or p.get("county")
    suburb = p.get("locality") or p.get("district") or ""
    if suburb == town:
        suburb = ""
    name = p.get("name") or ""
    parts = [street, suburb, town, p.get("state"), p.get("postcode")]
    if name and name == street:
        name = ""
    address = ", ".join(dict.fromkeys(x for x in parts if x and x != name))
    if not (name or address):
        return None
    if p.get("countrycode") and p["countrycode"].upper() not in ("ZA", "LS", "SZ"):
        address = ", ".join(x for x in (address, p.get("country")) if x)
    label = ", ".join(x for x in (name, address) if x)
    return {"id": f'{p.get("osm_type", "")}{p.get("osm_id", "")}', "name": name, "address": address or name,
            "label": label, "lat": round(float(lat), 6), "lng": round(float(lng), 6)}


# --- Google Places (New) -------------------------------------------------------------------------
def _google_suggest(q: str, session: str) -> list[dict]:
    body = {"input": q, "includedRegionCodes": ["za"], "languageCode": "en"}
    if session:
        body["sessionToken"] = session[:64]
    data = _get_json("https://places.googleapis.com/v1/places:autocomplete", data=json.dumps(body).encode(),
                     headers={"Content-Type": "application/json", "X-Goog-Api-Key": config.GOOGLE_PLACES_API_KEY})
    out = []
    for s in (data or {}).get("suggestions", [])[:6]:
        pp = s.get("placePrediction")
        if not pp:
            continue
        fmt = pp.get("structuredFormat") or {}
        main = (fmt.get("mainText") or {}).get("text") or ""
        rest = (fmt.get("secondaryText") or {}).get("text") or ""
        label = (pp.get("text") or {}).get("text") or ", ".join(x for x in (main, rest) if x)
        out.append({"id": pp.get("placeId", ""), "name": main, "address": rest or label, "label": label, "lat": None, "lng": None})
    return out


def _google_details(place_id: str, session: str) -> Optional[dict]:
    url = f"https://places.googleapis.com/v1/places/{urllib.parse.quote(place_id)}?languageCode=en"
    if session:
        url += "&sessionToken=" + urllib.parse.quote(session[:64])
    d = _get_json(url, headers={"X-Goog-Api-Key": config.GOOGLE_PLACES_API_KEY,
                                "X-Goog-FieldMask": "id,displayName,formattedAddress,location"})
    loc = (d or {}).get("location") or {}
    if "latitude" not in loc:
        return None
    return {"id": place_id, "name": ((d.get("displayName") or {}).get("text") or ""), "address": d.get("formattedAddress") or "",
            "label": d.get("formattedAddress") or "", "lat": round(float(loc["latitude"]), 6), "lng": round(float(loc["longitude"]), 6)}


# --- links built from a pin --------------------------------------------------------------------------
def pin_link(lat, lng, place_id: str = "", query: str = "") -> str:
    """A Google Maps link that opens on the exact pin."""
    base = "https://www.google.com/maps/search/?api=1&query="
    if place_id and query:
        return base + urllib.parse.quote_plus(query) + "&query_place_id=" + urllib.parse.quote(place_id)
    return f"{base}{float(lat):.6f},{float(lng):.6f}"


def coords_from_link(url: str) -> Optional[tuple[float, float]]:
    """The pin's coordinates when a Google Maps link is a pin link (ours, or one with @lat,lng)."""
    import re
    if not url:
        return None
    m = re.search(r"[?&]query=(-?\d{1,2}\.\d+),\s*(-?\d{1,3}\.\d+)", url) or re.search(r"@(-?\d{1,2}\.\d+),(-?\d{1,3}\.\d+)", url)
    if not m:
        return None
    lat, lng = float(m.group(1)), float(m.group(2))
    return (lat, lng) if -90 <= lat <= 90 and -180 <= lng <= 180 else None


def waze_link(lat: float, lng: float) -> str:
    return f"https://waze.com/ul?ll={lat:.6f},{lng:.6f}&navigate=yes"
