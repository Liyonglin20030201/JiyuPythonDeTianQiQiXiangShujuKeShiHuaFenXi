from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date
from sqlalchemy import func, desc

from app.database import get_db, RealtimeWeather, City, User
from app.schemas import RealtimeWeatherResponse, WeatherMapPoint
from app.auth import get_current_active_user
from app.cache import cache_service

router = APIRouter(prefix="/weather", tags=["实时天气"])


@router.get("/realtime", response_model=List[RealtimeWeatherResponse])
async def get_all_realtime_weather(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    cache_key = f"realtime_all_{skip}_{limit}"
    cached = await cache_service.get(cache_key)
    if cached:
        return cached

    subquery = db.query(
        RealtimeWeather.city_id,
        func.max(RealtimeWeather.observation_time).label('latest_time')
    ).group_by(RealtimeWeather.city_id).subquery()

    weathers = db.query(RealtimeWeather).join(
        subquery,
        (RealtimeWeather.city_id == subquery.c.city_id) &
        (RealtimeWeather.observation_time == subquery.c.latest_time)
    ).offset(skip).limit(limit).all()

    result = [RealtimeWeatherResponse.model_validate(w) for w in weathers]
    await cache_service.set(cache_key, result, expire=1800)
    return result


@router.get("/realtime/{city_id}", response_model=RealtimeWeatherResponse)
async def get_realtime_weather_by_city(
    city_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    cache_key = f"realtime_city_{city_id}"
    cached = await cache_service.get(cache_key)
    if cached:
        return cached

    weather = db.query(RealtimeWeather).filter(
        RealtimeWeather.city_id == city_id
    ).order_by(desc(RealtimeWeather.observation_time)).first()

    if not weather:
        raise HTTPException(status_code=404, detail="未找到该城市的实时天气数据")

    result = RealtimeWeatherResponse.model_validate(weather)
    await cache_service.set(cache_key, result, expire=1800)
    return result


@router.get("/map", response_model=List[WeatherMapPoint])
async def get_weather_map(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    cache_key = "weather_map_data"
    cached = await cache_service.get(cache_key)
    if cached:
        return [WeatherMapPoint(**item) for item in cached]

    subquery = db.query(
        RealtimeWeather.city_id,
        func.max(RealtimeWeather.observation_time).label('latest_time')
    ).group_by(RealtimeWeather.city_id).subquery()

    results = db.query(
        RealtimeWeather,
        City.city_name,
        City.longitude,
        City.latitude
    ).join(
        subquery,
        (RealtimeWeather.city_id == subquery.c.city_id) &
        (RealtimeWeather.observation_time == subquery.c.latest_time)
    ).join(
        City, City.id == RealtimeWeather.city_id
    ).all()

    map_points = [
        WeatherMapPoint(
            city_name=city_name,
            longitude=longitude,
            latitude=latitude,
            temperature=weather.temperature,
            weather_description=weather.weather_description or "未知",
            humidity=weather.humidity
        )
        for weather, city_name, longitude, latitude in results
    ]

    result_dicts = [p.model_dump() for p in map_points]
    await cache_service.set(cache_key, result_dicts, expire=1800)
    return map_points


@router.get("/hot", response_model=List[RealtimeWeatherResponse])
async def get_hot_cities_weather(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    cache_key = "hot_cities_weather"
    cached = await cache_service.get(cache_key)
    if cached:
        return cached

    hot_cities = db.query(City).filter(City.is_hot == True).all()
    city_ids = [c.id for c in hot_cities]

    if not city_ids:
        return []

    subquery = db.query(
        RealtimeWeather.city_id,
        func.max(RealtimeWeather.observation_time).label('latest_time')
    ).filter(RealtimeWeather.city_id.in_(city_ids)).group_by(RealtimeWeather.city_id).subquery()

    weathers = db.query(RealtimeWeather).join(
        subquery,
        (RealtimeWeather.city_id == subquery.c.city_id) &
        (RealtimeWeather.observation_time == subquery.c.latest_time)
    ).all()

    result = [RealtimeWeatherResponse.model_validate(w) for w in weathers]
    await cache_service.set(cache_key, result, expire=1800)
    return result


@router.get("/stats")
async def get_weather_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    subquery = db.query(
        RealtimeWeather.city_id,
        func.max(RealtimeWeather.observation_time).label('latest_time')
    ).group_by(RealtimeWeather.city_id).subquery()

    latest_weathers = db.query(RealtimeWeather).join(
        subquery,
        (RealtimeWeather.city_id == subquery.c.city_id) &
        (RealtimeWeather.observation_time == subquery.c.latest_time)
    ).all()

    if not latest_weathers:
        return {
            "avg_temperature": None,
            "max_temperature": None,
            "min_temperature": None,
            "avg_humidity": None,
            "city_count": 0
        }

    temps = [w.temperature for w in latest_weathers if w.temperature is not None]
    humids = [w.humidity for w in latest_weathers if w.humidity is not None]

    return {
        "avg_temperature": round(sum(temps) / len(temps), 1) if temps else None,
        "max_temperature": max(temps) if temps else None,
        "min_temperature": min(temps) if temps else None,
        "avg_humidity": round(sum(humids) / len(humids), 1) if humids else None,
        "city_count": len(latest_weathers)
    }
