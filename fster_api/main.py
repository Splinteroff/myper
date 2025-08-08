from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from database.crud import DatabaseManager
from config.db_config import settings
import logging

app = FastAPI()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Coords(BaseModel):
    latitude: str
    longitude: str
    height: str


class Level(BaseModel):
    winter: Optional[str] = ""
    summer: Optional[str] = ""
    autumn: Optional[str] = ""
    spring: Optional[str] = ""


class UserData(BaseModel):
    email: str
    fam: str
    name: str
    otc: str
    phone: str


class PerevalData(BaseModel):
    beauty_title: str
    title: str
    other_titles: str
    connect: str
    user: UserData
    coords: Coords
    level: Level
    images: List[dict]


@app.post("/submitData/", response_model=dict)
async def submit_data(data: PerevalData):
    db_manager = DatabaseManager(settings)
    try:
        if not all([data.title, data.user.email, data.user.phone]):
            raise HTTPException(status_code=400, detail="Missing required fields")

        pereval_id = db_manager.add_pereval(data.dict())
        return {"status": 200, "message": "Success", "id": pereval_id}
    except Exception as e:
        logger.error(f"Error submitting data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/submitData/{pereval_id}", response_model=dict)
async def get_pereval(pereval_id: int):
    db_manager = DatabaseManager(settings)
    pereval = db_manager.get_pereval_by_id(pereval_id)
    if not pereval:
        raise HTTPException(status_code=404, detail="Pereval not found")
    return pereval


@app.patch("/submitData/{pereval_id}", response_model=dict)
async def update_pereval(pereval_id: int, data: dict):
    db_manager = DatabaseManager(settings)
    success = db_manager.update_pereval(pereval_id, data)
    if not success:
        raise HTTPException(
            status_code=400,
            detail="Update failed - check pereval status or ID"
        )
    return {"status": 200, "message": "Updated successfully"}


@app.get("/submitData/", response_model=List[dict])
async def get_perevals_by_email(email: str):
    pass