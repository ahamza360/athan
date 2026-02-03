import json
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone, tzinfo
from typing import Any, Dict, Iterable, Optional

import logging
import requests
from dateutil import parser
from zoneinfo import ZoneInfo

from .base import Timings, TimingSource


@dataclass
class MyMasjidConfig:
    guid_id: str
    base_url: str = "https://time.my-masjid.com/api/TimingsInfoScreen/OneWeekMultiSalahTimings"
    referer_base: str = "https://time.my-masjid.com/timingscreen"
    user_agent: str = "AthanPi/1.0"
    timezone: str | None = None


class MyMasjidSource(TimingSource):
    def __init__(self, config: MyMasjidConfig) -> None:
        self.config = config

    def fetch(self, target_date: date) -> Timings:
        params = {
            "Day": target_date.day,
            "Month": target_date.month,
            "GuidId": self.config.guid_id,
        }
        headers = {
            "Accept": "application/json, text/plain, */*",
            "User-Agent": self.config.user_agent,
            "Referer": f"{self.config.referer_base}/{self.config.guid_id}",
        }
        resp = requests.get(self.config.base_url, params=params, headers=headers, timeout=20)
        resp.raise_for_status()
        raw = resp.json()

        tz = self.config.timezone or self._extract_timezone(raw)
        if not tz:
            logging.warning("No timezone in API response; falling back to UTC. Set ATHAN_TIMEZONE to override.")
            tz = "UTC"
        tzinfo = self._to_zoneinfo(tz)

        day_entry = self._select_day_entry(raw, target_date)
        if day_entry is None:
            raise ValueError("No timings found in API response")

        times = self._extract_times(day_entry, target_date, tzinfo)
        return Timings(date=target_date, timezone=tz, times=times)

    def _extract_timezone(self, raw: Any) -> Optional[str]:
        for key in ["TimeZoneId", "TimeZone", "Timezone", "TimeZoneName", "TimeZoneID", "TZID"]:
            value = self._find_first_value(raw, key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        for key in ["UTCOffset", "UtcOffset", "Offset"]:
            value = self._find_first_value(raw, key)
            if isinstance(value, (str, int, float)):
                return str(value)
        return None

    def _to_zoneinfo(self, tz: str) -> tzinfo:
        try:
            if tz.isdigit():
                tz = f"+{tz}:00"
            if tz.startswith("+") or tz.startswith("-"):
                hours, minutes = tz.split(":") if ":" in tz else (tz, "0")
                sign = 1 if hours.startswith("+") else -1
                h = int(hours.replace("+", "").replace("-", ""))
                m = int(minutes)
                offset = sign * (h * 3600 + m * 60)
                return timezone(timedelta(seconds=offset))
        except Exception:
            pass
        try:
            return ZoneInfo(tz)
        except Exception:
            return ZoneInfo("UTC")

    def _select_day_entry(self, raw: Any, target_date: date) -> Optional[Dict[str, Any]]:
        if isinstance(raw, dict) and isinstance(raw.get("salahTimings"), list):
            entries = [e for e in raw["salahTimings"] if isinstance(e, dict)]
        else:
            entries = list(self._find_day_entries(raw))
        if not entries:
            return None

        for entry in entries:
            entry_date = self._extract_date(entry, target_date)
            if entry_date == target_date:
                return entry

        return entries[0]

    def _find_day_entries(self, raw: Any) -> Iterable[Dict[str, Any]]:
        if isinstance(raw, dict):
            if self._looks_like_day_entry(raw):
                yield raw
            for value in raw.values():
                yield from self._find_day_entries(value)
        elif isinstance(raw, list):
            for item in raw:
                yield from self._find_day_entries(item)

    def _looks_like_day_entry(self, obj: Dict[str, Any]) -> bool:
        keys = {k.lower() for k in obj.keys()}
        prayer_keys = {"fajr", "dhuhr", "zuhr", "asr", "maghrib", "isha", "sunrise", "shouruq"}
        return len(keys.intersection(prayer_keys)) >= 3

    def _extract_date(self, entry: Dict[str, Any], target_date: date) -> Optional[date]:
        day = entry.get("day") or entry.get("Day")
        month = entry.get("month") or entry.get("Month")
        if isinstance(day, int) and isinstance(month, int):
            return date(target_date.year, month, day)
        for key in ["Date", "date", "Day", "GregorianDate", "DateString"]:
            val = entry.get(key)
            if not val:
                continue
            try:
                dt = parser.parse(str(val), dayfirst=False, yearfirst=False)
                return dt.date()
            except Exception:
                continue
        return None

    def _extract_times(self, entry: Dict[str, Any], target_date: date, tzinfo: tzinfo) -> Dict[str, datetime]:
        mapping = {
            "Fajr": ["Fajr", "fajr"],
            "Dhuhr": ["Dhuhr", "dhuhr", "Zuhr", "zuhr"],
            "Asr": ["Asr", "asr"],
            "Maghrib": ["Maghrib", "maghrib"],
            "Isha": ["Isha", "isha"],
            "Sunrise": ["Sunrise", "sunrise", "Shouruq", "shouruq"],
        }
        times: Dict[str, datetime] = {}
        for label, keys in mapping.items():
            value = self._extract_value(entry, keys)
            t = self._parse_time(value)
            if t is None:
                continue
            times[label] = datetime.combine(target_date, t, tzinfo=tzinfo)
        return times

    def _parse_time(self, value: Any) -> Optional[time]:
        if isinstance(value, dict):
            for key in ["salahTime", "SalahTime", "time", "Time"]:
                if key in value:
                    value = value[key]
                    break
        if isinstance(value, list) and value:
            return self._parse_time(value[0])
        try:
            dt = parser.parse(str(value))
            return dt.time()
        except Exception:
            return None

    def _extract_value(self, entry: Dict[str, Any], keys: list[str]) -> Any:
        for key in keys:
            if key in entry:
                return entry.get(key)
            lower_key = key.lower()
            if lower_key in entry:
                return entry.get(lower_key)
        return None

    def _find_first_value(self, raw: Any, key: str) -> Any:
        if isinstance(raw, dict):
            for k, v in raw.items():
                if k == key:
                    return v
                found = self._find_first_value(v, key)
                if found is not None:
                    return found
        elif isinstance(raw, list):
            for item in raw:
                found = self._find_first_value(item, key)
                if found is not None:
                    return found
        return None
