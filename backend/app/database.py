from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Date, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from app.config import settings
import enum


if settings.DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        settings.DATABASE_URL,
        echo=False,
        connect_args={"check_same_thread": False}
    )
else:
    engine = create_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=3600,
        echo=False
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="user", nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class City(Base):
    __tablename__ = "cities"

    id = Column(Integer, primary_key=True, index=True)
    city_name = Column(String(100), nullable=False)
    city_code = Column(String(20), unique=True, index=True)
    province = Column(String(50))
    country = Column(String(50), default="中国")
    longitude = Column(Float, nullable=False)
    latitude = Column(Float, nullable=False)
    is_hot = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    realtime_weathers = relationship("RealtimeWeather", back_populates="city", cascade="all, delete-orphan")
    historical_weathers = relationship("HistoricalWeather", back_populates="city", cascade="all, delete-orphan")
    forecasts = relationship("ForecastWeather", back_populates="city", cascade="all, delete-orphan")


class RealtimeWeather(Base):
    __tablename__ = "realtime_weathers"

    id = Column(Integer, primary_key=True, index=True)
    city_id = Column(Integer, ForeignKey("cities.id"), nullable=False, index=True)
    temperature = Column(Float, nullable=False)
    feels_like = Column(Float)
    humidity = Column(Integer, nullable=False)
    pressure = Column(Float)
    wind_speed = Column(Float)
    wind_direction = Column(String(20))
    wind_degree = Column(Integer)
    precipitation = Column(Float, default=0)
    visibility = Column(Float)
    weather_description = Column(String(100))
    weather_icon = Column(String(20))
    uv_index = Column(Integer)
    aqi = Column(Integer)
    observation_time = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    city = relationship("City", back_populates="realtime_weathers")


class HistoricalWeather(Base):
    __tablename__ = "historical_weathers"

    id = Column(Integer, primary_key=True, index=True)
    city_id = Column(Integer, ForeignKey("cities.id"), nullable=False, index=True)
    record_date = Column(Date, nullable=False, index=True)
    max_temperature = Column(Float)
    min_temperature = Column(Float)
    avg_temperature = Column(Float)
    humidity = Column(Integer)
    pressure = Column(Float)
    wind_speed = Column(Float)
    wind_direction = Column(String(20))
    precipitation = Column(Float, default=0)
    visibility = Column(Float)
    weather_description = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        {'schema': None},
    )

    city = relationship("City", back_populates="historical_weathers")


class ForecastWeather(Base):
    __tablename__ = "forecast_weathers"

    id = Column(Integer, primary_key=True, index=True)
    city_id = Column(Integer, ForeignKey("cities.id"), nullable=False, index=True)
    forecast_date = Column(Date, nullable=False, index=True)
    forecast_time = Column(DateTime)
    max_temperature = Column(Float)
    min_temperature = Column(Float)
    temperature = Column(Float)
    humidity = Column(Integer)
    pressure = Column(Float)
    wind_speed = Column(Float)
    wind_direction = Column(String(20))
    precipitation = Column(Float, default=0)
    weather_description = Column(String(100))
    weather_icon = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)

    city = relationship("City", back_populates="forecasts")


class DailyReport(Base):
    __tablename__ = "daily_reports"

    id = Column(Integer, primary_key=True, index=True)
    report_date = Column(Date, unique=True, index=True, nullable=False)
    city_count = Column(Integer, default=0)
    avg_temperature = Column(Float)
    max_temperature = Column(Float)
    min_temperature = Column(Float)
    avg_humidity = Column(Float)
    total_precipitation = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class WeeklyReport(Base):
    __tablename__ = "weekly_reports"

    id = Column(Integer, primary_key=True, index=True)
    year = Column(Integer, nullable=False)
    week_number = Column(Integer, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    city_count = Column(Integer, default=0)
    avg_temperature = Column(Float)
    max_temperature = Column(Float)
    min_temperature = Column(Float)
    avg_humidity = Column(Float)
    total_precipitation = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class MonthlyReport(Base):
    __tablename__ = "monthly_reports"

    id = Column(Integer, primary_key=True, index=True)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    city_count = Column(Integer, default=0)
    avg_temperature = Column(Float)
    max_temperature = Column(Float)
    min_temperature = Column(Float)
    avg_humidity = Column(Float)
    total_precipitation = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class SystemLog(Base):
    __tablename__ = "system_logs"

    id = Column(Integer, primary_key=True, index=True)
    log_level = Column(String(20), index=True)
    module = Column(String(50), index=True)
    message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    Base.metadata.create_all(bind=engine)
