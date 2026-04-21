from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date
from app.database import UserRole


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$")


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=100)


class UserLogin(BaseModel):
    username: str
    password: str


class UserUpdate(BaseModel):
    email: Optional[str] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    id: int
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None
    role: Optional[str] = None


class CityBase(BaseModel):
    city_name: str
    province: Optional[str] = None
    country: str = "中国"
    longitude: float
    latitude: float
    is_hot: bool = False


class CityCreate(CityBase):
    city_code: str


class CityUpdate(BaseModel):
    city_name: Optional[str] = None
    province: Optional[str] = None
    longitude: Optional[float] = None
    latitude: Optional[float] = None
    is_hot: Optional[bool] = None


class CityResponse(CityBase):
    id: int
    city_code: str
    created_at: datetime

    class Config:
        from_attributes = True


class RealtimeWeatherBase(BaseModel):
    temperature: float
    feels_like: Optional[float] = None
    humidity: int
    pressure: Optional[float] = None
    wind_speed: Optional[float] = None
    wind_direction: Optional[str] = None
    wind_degree: Optional[int] = None
    precipitation: float = 0
    visibility: Optional[float] = None
    weather_description: Optional[str] = None
    weather_icon: Optional[str] = None
    uv_index: Optional[int] = None
    aqi: Optional[int] = None
    observation_time: datetime


class RealtimeWeatherCreate(RealtimeWeatherBase):
    city_id: int


class RealtimeWeatherResponse(RealtimeWeatherBase):
    id: int
    city_id: int
    created_at: datetime
    city: Optional[CityResponse] = None

    class Config:
        from_attributes = True


class HistoricalWeatherBase(BaseModel):
    record_date: date
    max_temperature: Optional[float] = None
    min_temperature: Optional[float] = None
    avg_temperature: Optional[float] = None
    humidity: Optional[int] = None
    pressure: Optional[float] = None
    wind_speed: Optional[float] = None
    wind_direction: Optional[str] = None
    precipitation: float = 0
    visibility: Optional[float] = None
    weather_description: Optional[str] = None


class HistoricalWeatherCreate(HistoricalWeatherBase):
    city_id: int


class HistoricalWeatherResponse(HistoricalWeatherBase):
    id: int
    city_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ForecastWeatherBase(BaseModel):
    forecast_date: date
    forecast_time: Optional[datetime] = None
    max_temperature: Optional[float] = None
    min_temperature: Optional[float] = None
    temperature: Optional[float] = None
    humidity: Optional[int] = None
    pressure: Optional[float] = None
    wind_speed: Optional[float] = None
    wind_direction: Optional[str] = None
    precipitation: float = 0
    weather_description: Optional[str] = None
    weather_icon: Optional[str] = None


class ForecastWeatherCreate(ForecastWeatherBase):
    city_id: int


class ForecastWeatherResponse(ForecastWeatherBase):
    id: int
    city_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class WeatherStatistics(BaseModel):
    avg_temperature: Optional[float] = None
    max_temperature: Optional[float] = None
    min_temperature: Optional[float] = None
    avg_humidity: Optional[float] = None
    max_humidity: Optional[int] = None
    min_humidity: Optional[int] = None
    avg_wind_speed: Optional[float] = None
    max_wind_speed: Optional[float] = None
    total_precipitation: Optional[float] = None
    data_count: int = 0


class TrendData(BaseModel):
    date: date
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    precipitation: Optional[float] = None
    wind_speed: Optional[float] = None


class CityComparison(BaseModel):
    city_name: str
    avg_temperature: Optional[float] = None
    max_temperature: Optional[float] = None
    min_temperature: Optional[float] = None
    avg_humidity: Optional[float] = None
    total_precipitation: Optional[float] = None


class CorrelationData(BaseModel):
    x_value: float
    y_value: float
    x_label: str
    y_label: str


class DailyReportResponse(BaseModel):
    id: int
    report_date: date
    city_count: int
    avg_temperature: Optional[float] = None
    max_temperature: Optional[float] = None
    min_temperature: Optional[float] = None
    avg_humidity: Optional[float] = None
    total_precipitation: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class WeeklyReportResponse(BaseModel):
    id: int
    year: int
    week_number: int
    start_date: date
    end_date: date
    city_count: int
    avg_temperature: Optional[float] = None
    max_temperature: Optional[float] = None
    min_temperature: Optional[float] = None
    avg_humidity: Optional[float] = None
    total_precipitation: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class MonthlyReportResponse(BaseModel):
    id: int
    year: int
    month: int
    city_count: int
    avg_temperature: Optional[float] = None
    max_temperature: Optional[float] = None
    min_temperature: Optional[float] = None
    avg_humidity: Optional[float] = None
    total_precipitation: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PaginatedResponse(BaseModel):
    items: List
    total: int
    page: int
    page_size: int
    total_pages: int


class WeatherMapPoint(BaseModel):
    city_name: str
    longitude: float
    latitude: float
    temperature: float
    weather_description: str
    humidity: int
