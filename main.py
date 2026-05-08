from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import json
import os
import logging

# ── 로깅 설정 ─────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="SDA-API",
    description="Satellite Data Ingestion & Anomaly Scoring API",
    version="1.0.0"
)

# ── 데이터 모델 ───────────────────────────────────────────
class Satellite(BaseModel):
    name: str
    altitude_km: float
    inclination_deg: float
    eccentricity: float
    raan_deg: float
    orbit_type: Optional[str] = None

class SatelliteInDB(Satellite):
    id: int
    anomaly_score: float
    risk_level: str
    recommended_modality: str

# ── 데이터 저장소 (JSON 파일) ─────────────────────────────
DATA_FILE = "satellites.json"

def load_data() -> List[dict]:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data: List[dict]):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# ── 분석 함수 ─────────────────────────────────────────────
def classify_orbit(alt: float) -> str:
    if alt < 2000:    return "LEO"
    elif alt < 35786: return "MEO"
    elif alt == 35786: return "GEO"
    else:             return "HEO"

def calculate_anomaly_score(alt: float, ecc: float, inc: float) -> float:
    score = 0
    if alt < 300:    score += 40
    if ecc > 0.3:    score += 35
    if 85 < inc < 95: score += 15
    if alt < 160:    score += 10
    return min(score, 100)

def get_risk_level(score: float) -> str:
    if score >= 70:   return "HIGH"
    elif score >= 30: return "MEDIUM"
    else:             return "LOW"

def get_modality(alt: float, ecc: float) -> str:
    if ecc > 0.3:    return "TLE tracking"
    elif alt < 2000: return "EO + TLE fusion"
    else:            return "RF + TLE fusion"

# ── API 엔드포인트 ────────────────────────────────────────
@app.get("/")
def root():
    logger.info("Root endpoint accessed")
    return {
        "service": "SDA-API",
        "description": "Satellite Data Ingestion & Anomaly Scoring",
        "version": "1.0.0"
    }

@app.get("/satellites", response_model=List[SatelliteInDB])
def get_satellites():
    logger.info("GET /satellites requested")
    return load_data()

@app.post("/satellites", response_model=SatelliteInDB)
def register_satellite(sat: Satellite):
    logger.info(f"POST /satellites | name={sat.name} | alt={sat.altitude_km}km")
    data = load_data()

    # 분석
    orbit_type = classify_orbit(sat.altitude_km)
    score = calculate_anomaly_score(sat.altitude_km, sat.eccentricity, sat.inclination_deg)
    risk = get_risk_level(score)
    modality = get_modality(sat.altitude_km, sat.eccentricity)

    new_id = max([d["id"] for d in data], default=0) + 1

    new_sat = {
        "id": new_id,
        "name": sat.name,
        "altitude_km": sat.altitude_km,
        "inclination_deg": sat.inclination_deg,
        "eccentricity": sat.eccentricity,
        "raan_deg": sat.raan_deg,
        "orbit_type": orbit_type,
        "anomaly_score": score,
        "risk_level": risk,
        "recommended_modality": modality
    }

    data.append(new_sat)
    save_data(data)

    logger.info(f"Registered | id={new_id} | orbit={orbit_type} | score={score} | risk={risk}")
    return new_sat

@app.get("/satellites/{satellite_id}", response_model=SatelliteInDB)
def get_satellite(satellite_id: int):
    logger.info(f"GET /satellites/{satellite_id}")
    data = load_data()
    for sat in data:
        if sat["id"] == satellite_id:
            return sat
    raise HTTPException(status_code=404, detail="Satellite not found")

@app.get("/satellites/{satellite_id}/risk")
def get_risk(satellite_id: int):
    logger.info(f"GET /satellites/{satellite_id}/risk")
    data = load_data()
    for sat in data:
        if sat["id"] == satellite_id:
            return {
                "id": satellite_id,
                "name": sat["name"],
                "anomaly_score": sat["anomaly_score"],
                "risk_level": sat["risk_level"],
                "recommended_modality": sat["recommended_modality"]
            }
    raise HTTPException(status_code=404, detail="Satellite not found")

@app.get("/satellites/anomalies/list")
def get_anomalies():
    logger.info("GET /satellites/anomalies/list")
    data = load_data()
    anomalies = [s for s in data if s["risk_level"] in ["HIGH", "MEDIUM"]]
    logger.info(f"Anomalies found: {len(anomalies)}")
    return anomalies