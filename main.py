import os
from datetime import date, timedelta
from typing import Optional
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from plan import build_12_week_plan

load_dotenv()

API_KEY = os.getenv("INTERVALS_API_KEY")
ATHLETE_ID = os.getenv("INTERVALS_ATHLETE_ID", "i115519")
BASE_URL = "https://intervals.icu/api/v1"

app = FastAPI(title="Andreas Cycling Dashboard")


def get_auth():
    if not API_KEY:
        raise HTTPException(status_code=500, detail="INTERVALS_API_KEY not configured")
    return ("API_KEY", API_KEY)


@app.get("/api/athlete")
async def get_athlete():
    async with httpx.AsyncClient(timeout=15.0) as client:
        r = await client.get(f"{BASE_URL}/athlete/{ATHLETE_ID}", auth=get_auth())
        if r.status_code != 200:
            raise HTTPException(status_code=r.status_code, detail=r.text)
        data = r.json()
        sport = (data.get("sportSettings") or [{}])[0]
        return {
            "id": data.get("id"),
            "name": data.get("name", "Atlet"),
            "ftp": sport.get("ftp") or 285,
            "eftp": data.get("icu_eftp") or sport.get("ftp") or 285,
            "max_hr": sport.get("max_hr") or 204,
            "weight": data.get("weight"),
        }


@app.get("/api/activities")
async def get_activities(days: int = 180):
    newest = date.today().isoformat()
    oldest = (date.today() - timedelta(days=days)).isoformat()
    async with httpx.AsyncClient(timeout=20.0) as client:
        r = await client.get(
            f"{BASE_URL}/athlete/{ATHLETE_ID}/activities",
            params={"oldest": oldest, "newest": newest},
            auth=get_auth(),
        )
        if r.status_code != 200:
            raise HTTPException(status_code=r.status_code, detail=r.text)
        raw = r.json()

    activities = []
    for a in raw:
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
    return activities


@app.get("/api/wellness")
async def get_wellness(days: int = 180):
    newest = date.today().isoformat()
    oldest = (date.today() - timedelta(days=days)).isoformat()
    async with httpx.AsyncClient(timeout=20.0) as client:
        r = await client.get(
            f"{BASE_URL}/athlete/{ATHLETE_ID}/wellness",
            params={"oldest": oldest, "newest": newest},
            auth=get_auth(),
        )
        if r.status_code != 200:
            raise HTTPException(status_code=r.status_code, detail=r.text)
        raw = r.json()

    wellness = []
    for w in raw:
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
    return wellness


class WeightUpdateRequest(BaseModel):
    weight: float
    date: str


@app.put("/api/wellness/weight")
async def update_weight(req: WeightUpdateRequest):
    async with httpx.AsyncClient(timeout=15.0) as client:
        r = await client.put(
            f"{BASE_URL}/athlete/{ATHLETE_ID}/wellness/{req.date}",
            json={"weight": req.weight},
            auth=get_auth(),
        )
        if r.status_code not in (200, 201):
            raise HTTPException(status_code=r.status_code, detail=r.text)
        return {"status": "ok", "wellness": r.json()}


@app.get("/api/plan")
async def get_plan():
    return build_12_week_plan()


class PushWorkoutRequest(BaseModel):
    workout_id: str
    target_date: Optional[str] = None


@app.post("/api/push-workout")
async def push_workout(req: PushWorkoutRequest):
    plan = build_12_week_plan()
    found = None
    for w in plan:
        for wo in w["workouts"]:
            if wo["id"] == req.workout_id:
                found = wo
                break
        if found:
            break

    if not found:
        raise HTTPException(status_code=404, detail="Workout not found")

    event_date = req.target_date or found["date"]
    payload = {
        "category": "WORKOUT",
        "start_date_local": f"{event_date}T09:00:00",
        "type": "Ride",
        "name": found["title"],
        "description": f"{found['focus']} | Fokus: {found['metric']}\n\n{found['intervals_text']}",
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        r = await client.post(
            f"{BASE_URL}/athlete/{ATHLETE_ID}/events",
            json=payload,
            auth=get_auth(),
        )
        if r.status_code not in (200, 201):
            raise HTTPException(status_code=r.status_code, detail=r.text)
        return {"status": "ok", "event": r.json()}


@app.get("/api/download-zwo/{workout_id}")
async def download_zwo(workout_id: str):
    plan = build_12_week_plan()
    found = None
    for w in plan:
        for wo in w["workouts"]:
            if wo["id"] == workout_id:
                found = wo
                break
        if found:
            break

    if not found:
        raise HTTPException(status_code=404, detail="Workout not found")

    blocks_xml = ""
    for b in found["blocks"]:
        dur_sec = int(b["duration_min"] * 60)
        pwr = round(b["pct_ftp"] / 100.0, 2)
        blocks_xml += f'        <SteadyState Duration="{dur_sec}" Power="{pwr}" />\n'

    zwo = f"""<?xml version="1.0" encoding="UTF-8"?>
<workout_file>
    <author>Andreas Base Dashboard</author>
    <name>{found['title']}</name>
    <description>{found['focus']} - {found['metric']}</description>
    <sportType>bike</sportType>
    <workout>
{blocks_xml}    </workout>
</workout_file>
"""
    return Response(
        content=zwo,
        media_type="application/xml",
        headers={"Content-Disposition": f'attachment; filename="{workout_id}.zwo"'},
    )


app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
    return FileResponse("static/index.html")
