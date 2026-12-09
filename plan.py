from datetime import date, timedelta
from typing import List, Dict, Any

START_DATE = date(2026, 11, 30)  # Monday, Nov 30, 2026

def build_12_week_plan() -> List[Dict[str, Any]]:
    """
    12-week Base Training Plan (Mon-Fri, 2h/day in build weeks, ~60-75m in recovery weeks).
    Week 4 = Christmas recovery week (Dec 21-25).
    Week 8 = Recovery week (Jan 18-22).
    Week 12 = Recovery / transition week (Feb 15-19).
    """
    weeks = []
    
    week_configs = [
        # Block 1: Genopstart & Ren Aerob Base
        {"week": 1, "block": "Blok 1: Genopstart & Base", "type": "build", "ss_prog": "3x12m", "ss_reps": 3, "ss_dur": 12, "thr_prog": "3x10m", "thr_reps": 3, "thr_dur": 10, "z2_pct": 65, "note": "Blid genopstart efter 1,5 mdr. pause. Fokus på kadence og sadelkomfort."},
        {"week": 2, "block": "Blok 1: Genopstart & Base", "type": "build", "ss_prog": "3x15m", "ss_reps": 3, "ss_dur": 15, "thr_prog": "4x10m", "thr_reps": 4, "thr_dur": 10, "z2_pct": 67, "note": "Øger Sweet Spot og sub-tærskel volumen stille og roligt."},
        {"week": 3, "block": "Blok 1: Genopstart & Base", "type": "build", "ss_prog": "3x18m", "ss_reps": 3, "ss_dur": 18, "thr_prog": "3x15m", "thr_reps": 3, "thr_dur": 15, "z2_pct": 68, "note": "Sidste opbygningsuge før jule-restitution."},
        {"week": 4, "block": "Blok 1: Jul & Restitution", "type": "recovery", "ss_prog": "Ingen", "ss_reps": 0, "ss_dur": 0, "thr_prog": "Åbnere", "thr_reps": 0, "thr_dur": 0, "z2_pct": 60, "note": "Jule-restitutionsuge! ~60% volumen, rolige Z1/Z2-pas og god tid til julen."},
        
        # Block 2: Udvidet Sweet Spot & Aerob Volumen
        {"week": 5, "block": "Blok 2: Aerob Volumen & Sweet Spot", "type": "build", "ss_prog": "3x20m", "ss_reps": 3, "ss_dur": 20, "thr_prog": "4x4m VO2", "thr_reps": 4, "thr_dur": 4, "z2_pct": 68, "note": "Vi introducerer 1x ugentligt VO2max-vedligehold om torsdagen."},
        {"week": 6, "block": "Blok 2: Aerob Volumen & Sweet Spot", "type": "build", "ss_prog": "2x30m", "ss_reps": 2, "ss_dur": 30, "thr_prog": "4x4m VO2", "thr_reps": 4, "thr_dur": 4, "z2_pct": 70, "note": "Længere Sweet Spot blokke. Hold øje med EF og Pw:Hr om onsdagen."},
        {"week": 7, "block": "Blok 2: Aerob Volumen & Sweet Spot", "type": "build", "ss_prog": "2x35m", "ss_reps": 2, "ss_dur": 35, "thr_prog": "5x4m VO2", "thr_reps": 5, "thr_dur": 4, "z2_pct": 70, "note": "Høj aerob belastning før næste deload."},
        {"week": 8, "block": "Blok 2: Restitution", "type": "recovery", "ss_prog": "Ingen", "ss_reps": 0, "ss_dur": 0, "thr_prog": "Åbnere", "thr_reps": 0, "thr_dur": 0, "z2_pct": 60, "note": "Restitutionsuge – lad kroppen absorbere træningen."},

        # Block 3: Tung Base & Overgang
        {"week": 9, "block": "Blok 3: Tung Base", "type": "build", "ss_prog": "1x45m + 1x20m", "ss_reps": 2, "ss_dur": 32, "thr_prog": "3x8m Max", "thr_reps": 3, "thr_dur": 8, "z2_pct": 70, "note": "Maksimal aerob base-opbygning."},
        {"week": 10, "block": "Blok 3: Tung Base", "type": "build", "ss_prog": "2x40m", "ss_reps": 2, "ss_dur": 40, "thr_prog": "4x4m Max", "thr_reps": 4, "thr_dur": 4, "z2_pct": 72, "note": "80 min Sweet Spot i ét pas. Stærk udholdenhed."},
        {"week": 11, "block": "Blok 3: Tung Base", "type": "build", "ss_prog": "1x60m", "ss_reps": 1, "ss_dur": 60, "thr_prog": "5x4m Max", "thr_reps": 5, "thr_dur": 4, "z2_pct": 72, "note": "Kulmination på base-fasen!"},
        {"week": 12, "block": "Blok 3: Restitution & Overgang", "type": "recovery", "ss_prog": "Ingen", "ss_reps": 0, "ss_dur": 0, "thr_prog": "Åbnere", "thr_reps": 0, "thr_dur": 0, "z2_pct": 60, "note": "Afsluttende restitutionsuge før næste vinterblok."},
    ]

    for cfg in week_configs:
        w_num = cfg["week"]
        w_start = START_DATE + timedelta(weeks=w_num - 1)
        is_rec = cfg["type"] == "recovery"
        z2 = cfg["z2_pct"]

        workouts = []
        if is_rec:
            workouts = [
                {
                    "id": f"w{w_num}-mon",
                    "day": "Mandag",
                    "date": (w_start + timedelta(days=0)).isoformat(),
                    "title": f"Uge {w_num} Man: Rolig Z1/Z2 Restitution",
                    "duration_min": 60,
                    "focus": "Restitution",
                    "metric": "Lav puls",
                    "blocks": [
                        {"label": "Opvarmning", "duration_min": 10, "pct_ftp": 55, "zone": "Z1"},
                        {"label": "Rolig Z2", "duration_min": 40, "pct_ftp": 60, "zone": "Z2"},
                        {"label": "Nedkøling", "duration_min": 10, "pct_ftp": 50, "zone": "Z1"},
                    ],
                    "intervals_text": "- 10m 55%\n- 40m 60%\n- 10m 50%"
                },
                {
                    "id": f"w{w_num}-tue",
                    "day": "Tirsdag",
                    "date": (w_start + timedelta(days=1)).isoformat(),
                    "title": f"Uge {w_num} Tir: Z2 + Korte Åbnere",
                    "duration_min": 70,
                    "focus": "Vedligehold",
                    "metric": "Friskhed",
                    "blocks": [
                        {"label": "Opvarmning", "duration_min": 15, "pct_ftp": 58, "zone": "Z1"},
                        {"label": "3x (1m 95% + 4m 60%)", "duration_min": 15, "pct_ftp": 75, "zone": "Z3"},
                        {"label": "Rolig Z2", "duration_min": 30, "pct_ftp": 62, "zone": "Z2"},
                        {"label": "Nedkøling", "duration_min": 10, "pct_ftp": 50, "zone": "Z1"},
                    ],
                    "intervals_text": "- 15m 58%\n\n3x\n- 1m 95%\n- 4m 60%\n\n- 30m 62%\n- 10m 50%"
                },
                {
                    "id": f"w{w_num}-wed",
                    "day": "Onsdag",
                    "date": (w_start + timedelta(days=2)).isoformat(),
                    "title": f"Uge {w_num} Ons: Let Z2",
                    "duration_min": 60,
                    "focus": "Restitution",
                    "metric": "EF / Puls",
                    "blocks": [
                        {"label": "Rolig Z2", "duration_min": 60, "pct_ftp": 60, "zone": "Z2"},
                    ],
                    "intervals_text": "- 60m 60%"
                },
                {
                    "id": f"w{w_num}-thu",
                    "day": "Torsdag",
                    "date": (w_start + timedelta(days=3)).isoformat(),
                    "title": f"Uge {w_num} Tor: Fri / Let Spin (Juleaften i uge 4)",
                    "duration_min": 45,
                    "focus": "Aktiv Restitution",
                    "metric": "Overskud",
                    "blocks": [
                        {"label": "Let spin Z1", "duration_min": 45, "pct_ftp": 55, "zone": "Z1"},
                    ],
                    "intervals_text": "- 45m 55%"
                },
                {
                    "id": f"w{w_num}-fri",
                    "day": "Fredag",
                    "date": (w_start + timedelta(days=4)).isoformat(),
                    "title": f"Uge {w_num} Fre: Rolig Z2",
                    "duration_min": 60,
                    "focus": "Restitution",
                    "metric": "Klar til ny blok",
                    "blocks": [
                        {"label": "Rolig Z2", "duration_min": 60, "pct_ftp": 62, "zone": "Z2"},
                    ],
                    "intervals_text": "- 60m 62%"
                },
            ]
        else:
            # Build week: 5 x 120 min
            ss_total = cfg["ss_reps"] * (cfg["ss_dur"] + 5)
            ss_rem = max(10, 120 - 15 - ss_total - 10)
            
            is_vo2 = "VO2" in cfg["thr_prog"] or "Max" in cfg["thr_prog"]
            thr_work = cfg["thr_reps"] * cfg["thr_dur"]
            thr_rest = cfg["thr_reps"] * (4 if is_vo2 else 5)
            thr_rem = max(10, 120 - 20 - thr_work - thr_rest - 10)
            thr_pct = 112 if is_vo2 else 93

            workouts = [
                {
                    "id": f"w{w_num}-mon",
                    "day": "Mandag",
                    "date": (w_start + timedelta(days=0)).isoformat(),
                    "title": f"Uge {w_num} Man: Aerob Z2 + Kadence",
                    "duration_min": 120,
                    "focus": "Aerob Base & Teknik",
                    "metric": "Kadence 95-105 rpm",
                    "blocks": [
                        {"label": "Opvarmning", "duration_min": 15, "pct_ftp": 58, "zone": "Z1"},
                        {"label": "Z2 + 5x2m høj kadence", "duration_min": 95, "pct_ftp": z2, "zone": "Z2"},
                        {"label": "Nedkøling", "duration_min": 10, "pct_ftp": 52, "zone": "Z1"},
                    ],
                    "intervals_text": f"- 15m 58%\n\n5x\n- 2m {z2}% 100rpm\n- 8m {z2}% 85rpm\n\n- 45m {z2}%\n- 10m 52%"
                },
                {
                    "id": f"w{w_num}-tue",
                    "day": "Tirsdag",
                    "date": (w_start + timedelta(days=1)).isoformat(),
                    "title": f"Uge {w_num} Tir: Sweet Spot ({cfg['ss_prog']})",
                    "duration_min": 120,
                    "focus": "Sweet Spot (88-92%)",
                    "metric": "TTE / Tid i zone",
                    "blocks": [
                        {"label": "Opvarmning", "duration_min": 15, "pct_ftp": 60, "zone": "Z1"},
                        {"label": f"Sweet Spot {cfg['ss_prog']}", "duration_min": cfg["ss_reps"] * cfg["ss_dur"], "pct_ftp": 90, "zone": "Z3"},
                        {"label": "Pauser & Z2 fyld", "duration_min": ss_rem + (cfg["ss_reps"] * 5), "pct_ftp": z2, "zone": "Z2"},
                        {"label": "Nedkøling", "duration_min": 10, "pct_ftp": 52, "zone": "Z1"},
                    ],
                    "intervals_text": f"- 15m 60%\n\n{cfg['ss_reps']}x\n- {cfg['ss_dur']}m 90%\n- 5m 60%\n\n- {ss_rem}m {z2}%\n- 10m 52%"
                },
                {
                    "id": f"w{w_num}-wed",
                    "day": "Onsdag",
                    "date": (w_start + timedelta(days=2)).isoformat(),
                    "title": f"Uge {w_num} Ons: Fast Z2 Watt-anker ({z2}%)",
                    "duration_min": 120,
                    "focus": "Reference-pas",
                    "metric": "EF (NP/Puls) & Pw:Hr",
                    "blocks": [
                        {"label": "Opvarmning", "duration_min": 10, "pct_ftp": 58, "zone": "Z1"},
                        {"label": f"Stabilt Watt-anker ({z2}%)", "duration_min": 100, "pct_ftp": z2, "zone": "Z2"},
                        {"label": "Nedkøling", "duration_min": 10, "pct_ftp": 52, "zone": "Z1"},
                    ],
                    "intervals_text": f"- 10m 58%\n- 100m {z2}%\n- 10m 52%"
                },
                {
                    "id": f"w{w_num}-thu",
                    "day": "Torsdag",
                    "date": (w_start + timedelta(days=3)).isoformat(),
                    "title": f"Uge {w_num} Tor: {cfg['thr_prog']}",
                    "duration_min": 120,
                    "focus": "VO2max / Tærskel",
                    "metric": "Gns. Watt & HRR (60s)",
                    "blocks": [
                        {"label": "Opvarmning", "duration_min": 20, "pct_ftp": 60, "zone": "Z1"},
                        {"label": f"Intervaller {cfg['thr_prog']}", "duration_min": thr_work, "pct_ftp": thr_pct, "zone": "Z5" if is_vo2 else "Z4"},
                        {"label": "Pauser & Z2 fyld", "duration_min": thr_rest + thr_rem, "pct_ftp": z2, "zone": "Z2"},
                        {"label": "Nedkøling", "duration_min": 10, "pct_ftp": 52, "zone": "Z1"},
                    ],
                    "intervals_text": f"- 20m 60%\n\n{cfg['thr_reps']}x\n- {cfg['thr_dur']}m {thr_pct}%\n- {4 if is_vo2 else 5}m 55%\n\n- {thr_rem}m {z2}%\n- 10m 52%"
                },
                {
                    "id": f"w{w_num}-fri",
                    "day": "Fredag",
                    "date": (w_start + timedelta(days=4)).isoformat(),
                    "title": f"Uge {w_num} Fre: Lang Aerob / FatMax",
                    "duration_min": 120,
                    "focus": "Udholdenhed",
                    "metric": "Stabilitet før weekend",
                    "blocks": [
                        {"label": "Opvarmning", "duration_min": 10, "pct_ftp": 55, "zone": "Z1"},
                        {"label": "Lang Z2", "duration_min": 100, "pct_ftp": max(60, z2 - 4), "zone": "Z2"},
                        {"label": "Nedkøling", "duration_min": 10, "pct_ftp": 50, "zone": "Z1"},
                    ],
                    "intervals_text": f"- 10m 55%\n- 100m {max(60, z2 - 4)}%\n- 10m 50%"
                },
            ]

        weeks.append({
            "week": w_num,
            "start_date": w_start.isoformat(),
            "end_date": (w_start + timedelta(days=4)).isoformat(),
            "block": cfg["block"],
            "type": cfg["type"],
            "note": cfg["note"],
            "total_hours": round(sum(w["duration_min"] for w in workouts) / 60, 1),
            "workouts": workouts,
        })

    return weeks
