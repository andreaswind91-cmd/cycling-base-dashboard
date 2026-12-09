import json
import os
from datetime import date, datetime, timedelta
import httpx
from dotenv import load_dotenv

from plan import build_12_week_plan

load_dotenv()

API_KEY = os.getenv("INTERVALS_API_KEY")
ATHLETE_ID = os.getenv("INTERVALS_ATHLETE_ID", "i115519")
BASE_URL = "https://intervals.icu/api/v1"


def main():
    if not API_KEY:
        raise RuntimeError("INTERVALS_API_KEY environment variable is missing")

    auth = ("API_KEY", API_KEY)
    newest = date.today().isoformat()
    oldest = (date.today() - timedelta(days=180)).isoformat()

    with httpx.Client(timeout=20.0) as client:
        ath_res = client.get(f"{BASE_URL}/athlete/{ATHLETE_ID}", auth=auth)
        ath_res.raise_for_status()
        ath_raw = ath_res.json()
        sport = (ath_raw.get("sportSettings") or [{}])[0]
        athlete = {
            "id": ath_raw.get("id"),
            "name": ath_raw.get("name", "Atlet"),
            "ftp": sport.get("ftp") or 285,
            "eftp": ath_raw.get("icu_eftp") or sport.get("ftp") or 285,
            "max_hr": sport.get("max_hr") or 204,
            "weight": ath_raw.get("weight"),
        }

        act_res = client.get(
            f"{BASE_URL}/athlete/{ATHLETE_ID}/activities",
            params={"oldest": oldest, "newest": newest},
            auth=auth,
        )
        act_res.raise_for_status()
        raw_acts = act_res.json()

        well_res = client.get(
            f"{BASE_URL}/athlete/{ATHLETE_ID}/wellness",
            params={"oldest": oldest, "newest": newest},
            auth=auth,
        )
        well_res.raise_for_status()
        raw_wellness = well_res.json()

    activities = []
    for a in raw_acts:
        atype = a.get("type", "")
        if "Ride" not in atype and "Cycling" not in atype:
            continue
        np_w = a.get("icu_weighted_avg_watts") or a.get("weighted_average_watts") or a.get("average_watts")
        avg_hr = a.get("average_heartrate")
        ef = round(np_w / avg_hr, 2) if (np_w and avg_hr and avg_hr > 0) else None
        decoupling = a.get("decoupling")
        activities.append({
            "id": a.get("id"),
            "date": (a.get("start_date_local") or "")[:10],
            "name": a.get("name") or atype,
            "type": atype,
            "duration_min": round((a.get("moving_time") or 0) / 60, 1),
            "avg_watts": a.get("average_watts"),
            "np_watts": np_w,
            "avg_hr": avg_hr,
            "max_hr": a.get("max_heartrate"),
            "tss": a.get("icu_training_load"),
            "ef": ef,
            "decoupling": round(decoupling, 1) if decoupling is not None else None,
            "eftp": a.get("icu_eftp"),
            "ctl": a.get("icu_ctl"),
            "atl": a.get("icu_atl"),
            "zone_times": a.get("icu_zone_times") or [],
        })

    activities.sort(key=lambda x: x["date"], reverse=True)

    wellness = []
    for w in raw_wellness:
        sleep_secs = w.get("sleepSecs")
        entry = {
            "date": w.get("id"),
            "hrv": round(w["hrv"], 1) if w.get("hrv") is not None else None,
            "hrv_sdnn": round(w["hrvSDNN"], 1) if w.get("hrvSDNN") is not None else None,
            "resting_hr": w.get("restingHR"),
            "weight": round(w["weight"], 2) if w.get("weight") is not None else None,
            "sleep_hours": round(sleep_secs / 3600, 2) if sleep_secs else None,
            "sleep_score": w.get("sleepScore"),
            "readiness": w.get("readiness"),
            "spo2": w.get("spO2"),
            "respiration": round(w["respiration"], 1) if w.get("respiration") is not None else None,
            "vo2max": w.get("vo2max"),
            "ctl": round(w["ctl"], 1) if w.get("ctl") is not None else None,
            "atl": round(w["atl"], 1) if w.get("atl") is not None else None,
            "ramp_rate": round(w["rampRate"], 1) if w.get("rampRate") is not None else None,
        }
        if any(entry[k] is not None for k in ("hrv", "resting_hr", "weight", "sleep_hours", "sleep_score", "readiness", "vo2max")):
            wellness.append(entry)

    wellness.sort(key=lambda x: x["date"], reverse=True)

    output = {
        "updated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        "athlete": athlete,
        "activities": activities,
        "wellness": wellness,
        "plan": build_12_week_plan(),
    }

    os.makedirs("docs", exist_ok=True)
    with open("docs/data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Synced {len(activities)} activities and {len(wellness)} wellness entries to docs/data.json")


if __name__ == "__main__":
    main()
