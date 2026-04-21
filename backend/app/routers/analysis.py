from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date

from app.database import get_db, User
from app.schemas import CityComparison, CorrelationData
from app.auth import get_current_active_user
from app.data_analysis import data_analysis_service

router = APIRouter(prefix="/analysis", tags=["数据分析"])


@router.post("/compare", response_model=List[CityComparison])
async def compare_cities(
    city_ids: List[int],
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if len(city_ids) < 2:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="至少需要选择两个城市进行对比")
    
    return data_analysis_service.compare_cities(db, city_ids, start_date, end_date)


@router.get("/correlation")
async def get_correlation(
    city_id: int,
    x_metric: str = Query(..., regex="^(temperature|humidity|wind_speed|pressure|precipitation)$"),
    y_metric: str = Query(..., regex="^(temperature|humidity|wind_speed|pressure|precipitation)$"),
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if x_metric == y_metric:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="两个指标不能相同")
    
    correlation_data, correlation_coefficient = data_analysis_service.get_correlation(
        db, city_id, x_metric, y_metric, start_date, end_date
    )
    
    return {
        "correlation_coefficient": correlation_coefficient,
        "data": correlation_data,
        "interpretation": _interpret_correlation(correlation_coefficient)
    }


def _interpret_correlation(corr: float) -> str:
    if corr > 0.8:
        return "强正相关"
    elif corr > 0.5:
        return "中等正相关"
    elif corr > 0.2:
        return "弱正相关"
    elif corr > -0.2:
        return "几乎无相关"
    elif corr > -0.5:
        return "弱负相关"
    elif corr > -0.8:
        return "中等负相关"
    else:
        return "强负相关"


@router.get("/wind/{city_id}")
async def get_wind_analysis(
    city_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    from app.database import HistoricalWeather
    from sqlalchemy import func

    query = db.query(
        HistoricalWeather.wind_direction,
        HistoricalWeather.wind_speed,
        func.count().label('count')
    ).filter(HistoricalWeather.city_id == city_id)

    if start_date:
        query = query.filter(HistoricalWeather.record_date >= start_date)
    if end_date:
        query = query.filter(HistoricalWeather.record_date <= end_date)

    query = query.group_by(HistoricalWeather.wind_direction, HistoricalWeather.wind_speed)

    results = query.all()

    direction_order = ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]
    
    wind_data = {}
    for d in direction_order:
        wind_data[d] = []

    for direction, speed, count in results:
        if direction and direction in wind_data:
            wind_data[direction].append({
                "speed": speed,
                "count": count
            })

    return {
        "wind_rose": wind_data,
        "directions": direction_order
    }
