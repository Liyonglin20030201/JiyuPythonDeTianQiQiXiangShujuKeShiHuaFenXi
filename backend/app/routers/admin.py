from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db, User, SystemLog
from app.auth import get_current_admin
from app.scheduler import scheduler_service
from app.logger_service import log_service
from app.cache import cache_service

router = APIRouter(prefix="/admin", tags=["系统管理"])


@router.post("/refresh/realtime")
async def manual_refresh_realtime(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    background_tasks.add_task(scheduler_service.update_realtime_weather)
    log_service.log_info("admin", f"管理员 {current_admin.username} 触发手动刷新实时天气")
    return {"message": "实时天气数据刷新任务已提交"}


@router.post("/generate/daily-report")
async def manual_generate_daily_report(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    background_tasks.add_task(scheduler_service.generate_daily_report)
    log_service.log_info("admin", f"管理员 {current_admin.username} 触发生成日报表")
    return {"message": "日报表生成任务已提交"}


@router.post("/generate/weekly-report")
async def manual_generate_weekly_report(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    background_tasks.add_task(scheduler_service.generate_weekly_report)
    log_service.log_info("admin", f"管理员 {current_admin.username} 触发生成周报表")
    return {"message": "周报表生成任务已提交"}


@router.post("/generate/monthly-report")
async def manual_generate_monthly_report(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    background_tasks.add_task(scheduler_service.generate_monthly_report)
    log_service.log_info("admin", f"管理员 {current_admin.username} 触发生成月报表")
    return {"message": "月报表生成任务已提交"}


@router.post("/cache/clear")
async def clear_cache(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    try:
        import redis.asyncio as redis
        client = await cache_service.get_client()
        await client.flushdb()
        log_service.log_info("admin", f"管理员 {current_admin.username} 清除了所有缓存")
        return {"message": "缓存已清除"}
    except Exception as e:
        log_service.log_error("admin", f"清除缓存失败: {str(e)}")
        return {"message": "清除缓存失败", "error": str(e)}


@router.get("/logs")
async def get_system_logs(
    log_level: Optional[str] = None,
    module: Optional[str] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    return log_service.get_logs(
        db=db,
        log_level=log_level,
        module=module,
        start_time=start_time,
        end_time=end_time,
        page=page,
        page_size=page_size
    )


@router.get("/system/info")
async def get_system_info(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    import platform
    import sys
    from app.database import City, RealtimeWeather, HistoricalWeather, User

    return {
        "python_version": sys.version,
        "platform": platform.platform(),
        "database": {
            "cities_count": db.query(City).count(),
            "realtime_records": db.query(RealtimeWeather).count(),
            "historical_records": db.query(HistoricalWeather).count(),
            "users_count": db.query(User).count()
        },
        "scheduler": {
            "running": scheduler_service.scheduler.running if scheduler_service.scheduler else False
        }
    }
