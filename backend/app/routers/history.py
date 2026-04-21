from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import date, datetime
import io
import pandas as pd
from openpyxl import Workbook

from app.database import get_db, HistoricalWeather, City, User
from app.schemas import HistoricalWeatherResponse, HistoricalWeatherCreate, WeatherStatistics, TrendData, PaginatedResponse
from app.auth import get_current_active_user, get_current_admin
from app.data_analysis import data_analysis_service
from app.cache import cache_service

router = APIRouter(prefix="/history", tags=["历史天气"])


@router.get("/{city_id}", response_model=PaginatedResponse)
async def get_historical_weather(
    city_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(HistoricalWeather).filter(HistoricalWeather.city_id == city_id)
    
    if start_date:
        query = query.filter(HistoricalWeather.record_date >= start_date)
    if end_date:
        query = query.filter(HistoricalWeather.record_date <= end_date)
    
    total = query.count()
    records = query.order_by(desc(HistoricalWeather.record_date)).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    items = [HistoricalWeatherResponse.model_validate(r) for r in records]
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.get("/{city_id}/statistics", response_model=WeatherStatistics)
async def get_historical_statistics(
    city_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    cache_key = f"stats_{city_id}_{start_date}_{end_date}"
    cached = await cache_service.get(cache_key)
    if cached:
        return WeatherStatistics(**cached)
    
    stats = data_analysis_service.get_statistics(db, city_id, start_date, end_date)
    
    await cache_service.set(cache_key, stats.model_dump(), expire=3600)
    return stats


@router.get("/{city_id}/trend/daily", response_model=List[TrendData])
async def get_daily_trend(
    city_id: int,
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if start_date > end_date:
        raise HTTPException(status_code=400, detail="开始日期不能晚于结束日期")
    
    return data_analysis_service.get_daily_trend(db, city_id, start_date, end_date)


@router.get("/{city_id}/trend/monthly", response_model=List[TrendData])
async def get_monthly_trend(
    city_id: int,
    year: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return data_analysis_service.get_monthly_trend(db, city_id, year)


@router.get("/{city_id}/trend/yearly", response_model=List[TrendData])
async def get_yearly_trend(
    city_id: int,
    start_year: int,
    end_year: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if start_year > end_year:
        raise HTTPException(status_code=400, detail="开始年份不能晚于结束年份")
    
    return data_analysis_service.get_yearly_trend(db, city_id, start_year, end_year)


@router.get("/export/{city_id}")
async def export_historical_data(
    city_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    format: str = Query("excel", regex="^(excel|csv)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    city = db.query(City).filter(City.id == city_id).first()
    if not city:
        raise HTTPException(status_code=404, detail="城市不存在")
    
    query = db.query(HistoricalWeather).filter(HistoricalWeather.city_id == city_id)
    if start_date:
        query = query.filter(HistoricalWeather.record_date >= start_date)
    if end_date:
        query = query.filter(HistoricalWeather.record_date <= end_date)
    
    records = query.order_by(HistoricalWeather.record_date).all()
    
    if not records:
        raise HTTPException(status_code=404, detail="没有数据可导出")
    
    data = []
    for r in records:
        data.append({
            "日期": r.record_date,
            "最高气温(℃)": r.max_temperature,
            "最低气温(℃)": r.min_temperature,
            "平均气温(℃)": r.avg_temperature,
            "湿度(%)": r.humidity,
            "气压(hPa)": r.pressure,
            "风速(m/s)": r.wind_speed,
            "风向": r.wind_direction,
            "降水量(mm)": r.precipitation,
            "能见度(km)": r.visibility,
            "天气状况": r.weather_description
        })
    
    df = pd.DataFrame(data)
    
    if format == "csv":
        output = io.StringIO()
        df.to_csv(output, index=False, encoding="utf-8-sig")
        output.seek(0)
        return StreamingResponse(
            io.BytesIO(output.getvalue().encode("utf-8-sig")),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={city.city_name}_天气数据.csv"}
        )
    else:
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name="天气数据")
        
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={city.city_name}_天气数据.xlsx"}
        )


@router.post("/", status_code=201)
async def create_historical_record(
    data: HistoricalWeatherCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    existing = db.query(HistoricalWeather).filter(
        HistoricalWeather.city_id == data.city_id,
        HistoricalWeather.record_date == data.record_date
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="该日期的数据已存在")
    
    record = HistoricalWeather(**data.model_dump())
    db.add(record)
    db.commit()
    
    return {"message": "数据已添加", "id": record.id}


@router.get("/anomalies/{city_id}")
async def detect_anomalies(
    city_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    sigma: float = Query(2.0, ge=1.0, le=5.0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return data_analysis_service.detect_anomalies(db, city_id, start_date, end_date, sigma)
