from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import datetime, date

from app.database import get_db, ForecastWeather, City, User
from app.schemas import ForecastWeatherResponse
from app.auth import get_current_active_user
from app.cache import cache_service

router = APIRouter(prefix="/forecast", tags=["天气预报"])


@router.get("/{city_id}", response_model=List[ForecastWeatherResponse])
async def get_forecast_by_city(
    city_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    cache_key = f"forecast_{city_id}"
    cached = await cache_service.get(cache_key)
    if cached:
        return [ForecastWeatherResponse(**item) for item in cached]

    forecasts = db.query(ForecastWeather).filter(
        ForecastWeather.city_id == city_id,
        ForecastWeather.forecast_date >= date.today()
    ).order_by(ForecastWeather.forecast_date).all()

    result = [ForecastWeatherResponse.model_validate(f) for f in forecasts]
    result_dicts = [r.model_dump() for r in result]
    await cache_service.set(cache_key, result_dicts, expire=3600)
    return result


@router.get("/", response_model=List[ForecastWeatherResponse])
async def get_all_forecasts(
    forecast_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(ForecastWeather)
    
    if forecast_date:
        query = query.filter(ForecastWeather.forecast_date == forecast_date)
    else:
        query = query.filter(ForecastWeather.forecast_date >= date.today())
    
    forecasts = query.order_by(ForecastWeather.city_id, ForecastWeather.forecast_date).all()
    return forecasts
