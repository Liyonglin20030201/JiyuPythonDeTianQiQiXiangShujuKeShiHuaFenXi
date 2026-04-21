from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import date, datetime

from app.database import get_db, DailyReport, WeeklyReport, MonthlyReport, User
from app.schemas import DailyReportResponse, WeeklyReportResponse, MonthlyReportResponse
from app.auth import get_current_active_user, get_current_admin

router = APIRouter(prefix="/reports", tags=["报表管理"])


@router.get("/daily", response_model=List[DailyReportResponse])
async def get_daily_reports(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    skip: int = 0,
    limit: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(DailyReport)
    
    if start_date:
        query = query.filter(DailyReport.report_date >= start_date)
    if end_date:
        query = query.filter(DailyReport.report_date <= end_date)
    
    reports = query.order_by(desc(DailyReport.report_date)).offset(skip).limit(limit).all()
    return reports


@router.get("/daily/{report_date}", response_model=DailyReportResponse)
async def get_daily_report(
    report_date: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    report = db.query(DailyReport).filter(DailyReport.report_date == report_date).first()
    if not report:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="日报表不存在")
    return report


@router.get("/weekly", response_model=List[WeeklyReportResponse])
async def get_weekly_reports(
    year: Optional[int] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(WeeklyReport)
    
    if year:
        query = query.filter(WeeklyReport.year == year)
    
    reports = query.order_by(desc(WeeklyReport.year), desc(WeeklyReport.week_number)).offset(skip).limit(limit).all()
    return reports


@router.get("/weekly/{year}/{week_number}", response_model=WeeklyReportResponse)
async def get_weekly_report(
    year: int,
    week_number: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    report = db.query(WeeklyReport).filter(
        WeeklyReport.year == year,
        WeeklyReport.week_number == week_number
    ).first()
    if not report:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="周报表不存在")
    return report


@router.get("/monthly", response_model=List[MonthlyReportResponse])
async def get_monthly_reports(
    year: Optional[int] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(MonthlyReport)
    
    if year:
        query = query.filter(MonthlyReport.year == year)
    
    reports = query.order_by(desc(MonthlyReport.year), desc(MonthlyReport.month)).offset(skip).limit(limit).all()
    return reports


@router.get("/monthly/{year}/{month}", response_model=MonthlyReportResponse)
async def get_monthly_report(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    report = db.query(MonthlyReport).filter(
        MonthlyReport.year == year,
        MonthlyReport.month == month
    ).first()
    if not report:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="月报表不存在")
    return report
