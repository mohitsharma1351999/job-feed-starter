"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

# Query keys that are campaign tags, not part of the posting itself.
_TRACKING_KEYS = {"fbclid", "gclid", "igshid", "mc_cid", "mc_eid", "ref", "ref_src"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.casefold(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = [int(n) for n in re.findall(r"\d+", e)]
    return min(nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _canonical_url(url):
    """Drop tracking query params so the same posting is one key."""
    if not url:
        return ""
    parts = urlsplit(url.strip())
    query = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if k.lower() not in _TRACKING_KEYS and not k.lower().startswith("utm_")
    ]
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, urlencode(query), ""))

def _dedupe_key(job):
    return (
        job["company"].strip().casefold(),
        job["title"].strip().casefold(),
        normalize_city(job["city"]).casefold(),
        _canonical_url(job.get("url", "")),
    )

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = _dedupe_key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter a cleaned feed. City is matched after alias normalization.

    `role_contains` is a case-insensitive substring of the job title.
    Results are newest `posted_on` first.
    """
    if fresher_only:
        rows = fresher_feed(jobs)
    else:
        rows = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city).casefold()
        rows = [j for j in rows if j["city"].casefold() == want]
    if role_contains and role_contains.strip():
        needle = role_contains.strip().casefold()
        rows = [j for j in rows if needle in j["title"].casefold()]
    return sorted(rows, key=lambda j: j.get("posted_on") or "", reverse=True)
