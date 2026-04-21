from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime, timedelta, date
from sqlalchemy.orm import Session
from typing import Optional
import logging

from app.database import get_db, SessionLocal, City, RealtimeWeather, HistoricalWeather, DailyReport, WeeklyReport, MonthlyReport
from app.data_collection import WeatherAPIService
from app.data_analysis import DataAnalysisService

logger = logging.getLogger(__name__)


class SchedulerService:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.weather_service = WeatherAPIService()

    async def start(self):
        self.scheduler.add_job(
            self.update_realtime_weather,
            IntervalTrigger(minutes=30),
            id="update_realtime_weather",
            name="更新实时天气数据",
            replace_existing=True
        )

        self.scheduler.add_job(
            self.generate_daily_report,
            CronTrigger(hour=23, minute=59),
            id="generate_daily_report",
            name="生成日报表",
            replace_existing=True
        )

        self.scheduler.add_job(
            self.generate_weekly_report,
            CronTrigger(day_of_week=6, hour=23, minute=59),
            id="generate_weekly_report",
            name="生成周报表",
            replace_existing=True
        )

        self.scheduler.add_job(
            self.generate_monthly_report,
            CronTrigger(day=1, hour=0, minute=5),
            id="generate_monthly_report",
            name="生成月报表",
            replace_existing=True
        )

        self.scheduler.start()
        logger.info("定时任务服务已启动")

    async def stop(self):
        self.scheduler.shutdown()
        logger.info("定时任务服务已停止")

    async def update_realtime_weather(self):
        logger.info("开始更新实时天气数据...")
        db = SessionLocal()
        try:
            cities = db.query(City).all()
            updated_count = 0

            for city in cities:
                try:
                    weather_data = await self.weather_service.get_current_weather_by_coords(
                        city.latitude,
                        city.longitude
                    )

                    if weather_data:
                        existing = db.query(RealtimeWeather).filter(
                            RealtimeWeather.city_id == city.id,
                            RealtimeWeather.observation_time == datetime.fromisoformat(weather_data['observation_time'])
                        ).first()

                        if not existing:
                            realtime_weather = RealtimeWeather(
                                city_id=city.id,
                                temperature=weather_data['temperature'],
                                feels_like=weather_data.get('feels_like'),
                                humidity=weather_data['humidity'],
                                pressure=weather_data.get('pressure'),
                                wind_speed=weather_data.get('wind_speed'),
                                wind_direction=weather_data.get('wind_direction'),
                                wind_degree=weather_data.get('wind_degree'),
                                precipitation=weather_data.get('precipitation', 0),
                                visibility=weather_data.get('visibility'),
                                weather_description=weather_data.get('weather_description'),
                                weather_icon=weather_data.get('weather_icon'),
                                observation_time=datetime.fromisoformat(weather_data['observation_time'])
                            )
                            db.add(realtime_weather)
                            updated_count += 1
                except Exception as e:
                    logger.error(f"更新城市 {city.city_name} 天气数据失败: {str(e)}")
                    continue

            db.commit()
            logger.info(f"实时天气数据更新完成，共更新 {updated_count} 条记录")
        except Exception as e:
            logger.error(f"更新实时天气数据失败: {str(e)}")
            db.rollback()
        finally:
            db.close()

    async def generate_daily_report(self):
        logger.info("开始生成日报表...")
        db = SessionLocal()
        try:
            today = date.today()
            yesterday = today - timedelta(days=1)

            existing = db.query(DailyReport).filter(DailyReport.report_date == yesterday).first()
            if existing:
                logger.info(f"日报表 {yesterday} 已存在，跳过生成")
                return

            from sqlalchemy import func

            result = db.query(
                func.count(HistoricalWeather.city_id.distinct()).label('city_count'),
                func.avg(HistoricalWeather.avg_temperature).label('avg_temp'),
                func.max(HistoricalWeather.max_temperature).label('max_temp'),
                func.min(HistoricalWeather.min_temperature).label('min_temp'),
                func.avg(HistoricalWeather.humidity).label('avg_humidity'),
                func.sum(HistoricalWeather.precipitation).label('total_precip')
            ).filter(HistoricalWeather.record_date == yesterday).first()

            if result:
                report = DailyReport(
                    report_date=yesterday,
                    city_count=result.city_count or 0,
                    avg_temperature=round(result.avg_temp, 1) if result.avg_temp else None,
                    max_temperature=round(result.max_temp, 1) if result.max_temp else None,
                    min_temperature=round(result.min_temp, 1) if result.min_temp else None,
                    avg_humidity=round(result.avg_humidity, 1) if result.avg_humidity else None,
                    total_precipitation=round(result.total_precip, 1) if result.total_precip else 0
                )
                db.add(report)
                db.commit()
                logger.info(f"日报表 {yesterday} 生成完成")
        except Exception as e:
            logger.error(f"生成日报表失败: {str(e)}")
            db.rollback()
        finally:
            db.close()

    async def generate_weekly_report(self):
        logger.info("开始生成周报表...")
        db = SessionLocal()
        try:
            today = date.today()
            start_of_week = today - timedelta(days=today.weekday())
            end_of_week = start_of_week + timedelta(days=6)

            existing = db.query(WeeklyReport).filter(
                WeeklyReport.year == today.year,
                WeeklyReport.week_number == today.isocalendar()[1]
            ).first()

            if existing:
                logger.info(f"周报表 第{today.isocalendar()[1]}周 已存在，跳过生成")
                return

            from sqlalchemy import func

            result = db.query(
                func.count(HistoricalWeather.city_id.distinct()).label('city_count'),
                func.avg(HistoricalWeather.avg_temperature).label('avg_temp'),
                func.max(HistoricalWeather.max_temperature).label('max_temp'),
                func.min(HistoricalWeather.min_temperature).label('min_temp'),
                func.avg(HistoricalWeather.humidity).label('avg_humidity'),
                func.sum(HistoricalWeather.precipitation).label('total_precip')
            ).filter(
                HistoricalWeather.record_date >= start_of_week,
                HistoricalWeather.record_date <= end_of_week
            ).first()

            if result:
                report = WeeklyReport(
                    year=today.year,
                    week_number=today.isocalendar()[1],
                    start_date=start_of_week,
                    end_date=end_of_week,
                    city_count=result.city_count or 0,
                    avg_temperature=round(result.avg_temp, 1) if result.avg_temp else None,
                    max_temperature=round(result.max_temp, 1) if result.max_temp else None,
                    min_temperature=round(result.min_temp, 1) if result.min_temp else None,
                    avg_humidity=round(result.avg_humidity, 1) if result.avg_humidity else None,
                    total_precipitation=round(result.total_precip, 1) if result.total_precip else 0
                )
                db.add(report)
                db.commit()
                logger.info(f"周报表 第{today.isocalendar()[1]}周 生成完成")
        except Exception as e:
            logger.error(f"生成周报表失败: {str(e)}")
            db.rollback()
        finally:
            db.close()

    async def generate_monthly_report(self):
        logger.info("开始生成月报表...")
        db = SessionLocal()
        try:
            today = date.today()
            last_month = today.month - 1 if today.month > 1 else 12
            last_year = today.year if today.month > 1 else today.year - 1

            existing = db.query(MonthlyReport).filter(
                MonthlyReport.year == last_year,
                MonthlyReport.month == last_month
            ).first()

            if existing:
                logger.info(f"月报表 {last_year}年{last_month}月 已存在，跳过生成")
                return

            from sqlalchemy import func, extract

            result = db.query(
                func.count(HistoricalWeather.city_id.distinct()).label('city_count'),
                func.avg(HistoricalWeather.avg_temperature).label('avg_temp'),
                func.max(HistoricalWeather.max_temperature).label('max_temp'),
                func.min(HistoricalWeather.min_temperature).label('min_temp'),
                func.avg(HistoricalWeather.humidity).label('avg_humidity'),
                func.sum(HistoricalWeather.precipitation).label('total_precip')
            ).filter(
                extract('year', HistoricalWeather.record_date) == last_year,
                extract('month', HistoricalWeather.record_date) == last_month
            ).first()

            if result:
                report = MonthlyReport(
                    year=last_year,
                    month=last_month,
                    city_count=result.city_count or 0,
                    avg_temperature=round(result.avg_temp, 1) if result.avg_temp else None,
                    max_temperature=round(result.max_temp, 1) if result.max_temp else None,
                    min_temperature=round(result.min_temp, 1) if result.min_temp else None,
                    avg_humidity=round(result.avg_humidity, 1) if result.avg_humidity else None,
                    total_precipitation=round(result.total_precip, 1) if result.total_precip else 0
                )
                db.add(report)
                db.commit()
                logger.info(f"月报表 {last_year}年{last_month}月 生成完成")
        except Exception as e:
            logger.error(f"生成月报表失败: {str(e)}")
            db.rollback()
        finally:
            db.close()

    async def manual_update_realtime(self):
        await self.update_realtime_weather()


scheduler_service = SchedulerService()


async def get_scheduler_service() -> SchedulerService:
    return scheduler_service
