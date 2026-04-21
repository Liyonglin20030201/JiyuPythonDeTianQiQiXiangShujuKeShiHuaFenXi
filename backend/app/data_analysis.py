from typing import List, Optional, Dict, Any, Tuple
from datetime import date, datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_

from app.database import HistoricalWeather, RealtimeWeather, City
from app.schemas import WeatherStatistics, TrendData, CityComparison, CorrelationData
import numpy as np


class DataAnalysisService:
    @staticmethod
    def clean_data(
        db: Session,
        city_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> int:
        query = db.query(HistoricalWeather).filter(HistoricalWeather.city_id == city_id)
        
        if start_date:
            query = query.filter(HistoricalWeather.record_date >= start_date)
        if end_date:
            query = query.filter(HistoricalWeather.record_date <= end_date)
        
        records = query.all()
        cleaned_count = 0
        
        for record in records:
            if record.temperature is None:
                if record.avg_temperature is not None:
                    record.temperature = record.avg_temperature
                else:
                    record.temperature = DataAnalysisService._impute_temperature(
                        db, city_id, record.record_date
                    )
            
            if record.humidity is None:
                record.humidity = DataAnalysisService._impute_humidity(
                    db, city_id, record.record_date
                )
            
            if record.temperature is not None and (record.temperature < -50 or record.temperature > 50):
                record.temperature = DataAnalysisService._impute_temperature(
                    db, city_id, record.record_date
                )
            
            if record.humidity is not None and (record.humidity < 0 or record.humidity > 100):
                record.humidity = DataAnalysisService._impute_humidity(
                    db, city_id, record.record_date
                )
            
            cleaned_count += 1
        
        db.commit()
        return cleaned_count

    @staticmethod
    def _impute_temperature(db: Session, city_id: int, target_date: date) -> Optional[float]:
        similar_dates = db.query(HistoricalWeather).filter(
            HistoricalWeather.city_id == city_id,
            HistoricalWeather.avg_temperature.isnot(None),
            func.extract('month', HistoricalWeather.record_date) == target_date.month
        ).order_by(func.abs(
            func.extract('day', HistoricalWeather.record_date) - target_date.day
        )).limit(5).all()
        
        if similar_dates:
            temps = [d.avg_temperature for d in similar_dates if d.avg_temperature is not None]
            if temps:
                return sum(temps) / len(temps)
        return None

    @staticmethod
    def _impute_humidity(db: Session, city_id: int, target_date: date) -> Optional[int]:
        similar_dates = db.query(HistoricalWeather).filter(
            HistoricalWeather.city_id == city_id,
            HistoricalWeather.humidity.isnot(None),
            func.extract('month', HistoricalWeather.record_date) == target_date.month
        ).order_by(func.abs(
            func.extract('day', HistoricalWeather.record_date) - target_date.day
        )).limit(5).all()
        
        if similar_dates:
            humids = [d.humidity for d in similar_dates if d.humidity is not None]
            if humids:
                return int(sum(humids) / len(humids))
        return None

    @staticmethod
    def get_statistics(
        db: Session,
        city_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> WeatherStatistics:
        query = db.query(
            func.avg(HistoricalWeather.avg_temperature).label('avg_temp'),
            func.max(HistoricalWeather.max_temperature).label('max_temp'),
            func.min(HistoricalWeather.min_temperature).label('min_temp'),
            func.avg(HistoricalWeather.humidity).label('avg_humidity'),
            func.max(HistoricalWeather.humidity).label('max_humidity'),
            func.min(HistoricalWeather.humidity).label('min_humidity'),
            func.avg(HistoricalWeather.wind_speed).label('avg_wind'),
            func.max(HistoricalWeather.wind_speed).label('max_wind'),
            func.sum(HistoricalWeather.precipitation).label('total_precip'),
            func.count().label('count')
        ).filter(HistoricalWeather.city_id == city_id)
        
        if start_date:
            query = query.filter(HistoricalWeather.record_date >= start_date)
        if end_date:
            query = query.filter(HistoricalWeather.record_date <= end_date)
        
        result = query.first()
        
        return WeatherStatistics(
            avg_temperature=round(result.avg_temp, 1) if result.avg_temp else None,
            max_temperature=round(result.max_temp, 1) if result.max_temp else None,
            min_temperature=round(result.min_temp, 1) if result.min_temp else None,
            avg_humidity=round(result.avg_humidity, 1) if result.avg_humidity else None,
            max_humidity=result.max_humidity,
            min_humidity=result.min_humidity,
            avg_wind_speed=round(result.avg_wind, 1) if result.avg_wind else None,
            max_wind_speed=round(result.max_wind, 1) if result.max_wind else None,
            total_precipitation=round(result.total_precip, 1) if result.total_precip else 0,
            data_count=result.count
        )

    @staticmethod
    def get_daily_trend(
        db: Session,
        city_id: int,
        start_date: date,
        end_date: date
    ) -> List[TrendData]:
        records = db.query(HistoricalWeather).filter(
            HistoricalWeather.city_id == city_id,
            HistoricalWeather.record_date >= start_date,
            HistoricalWeather.record_date <= end_date
        ).order_by(HistoricalWeather.record_date).all()
        
        return [
            TrendData(
                date=r.record_date,
                temperature=r.avg_temperature,
                humidity=r.humidity,
                precipitation=r.precipitation,
                wind_speed=r.wind_speed
            )
            for r in records
        ]

    @staticmethod
    def get_monthly_trend(
        db: Session,
        city_id: int,
        year: int
    ) -> List[TrendData]:
        from sqlalchemy import extract
        
        records = db.query(
            extract('month', HistoricalWeather.record_date).label('month'),
            func.avg(HistoricalWeather.avg_temperature).label('avg_temp'),
            func.avg(HistoricalWeather.humidity).label('avg_humidity'),
            func.sum(HistoricalWeather.precipitation).label('total_precip'),
            func.avg(HistoricalWeather.wind_speed).label('avg_wind')
        ).filter(
            HistoricalWeather.city_id == city_id,
            extract('year', HistoricalWeather.record_date) == year
        ).group_by(
            extract('month', HistoricalWeather.record_date)
        ).order_by('month').all()
        
        return [
            TrendData(
                date=date(year, int(r.month), 1),
                temperature=round(r.avg_temp, 1) if r.avg_temp else None,
                humidity=int(r.avg_humidity) if r.avg_humidity else None,
                precipitation=round(r.total_precip, 1) if r.total_precip else 0,
                wind_speed=round(r.avg_wind, 1) if r.avg_wind else None
            )
            for r in records
        ]

    @staticmethod
    def get_yearly_trend(
        db: Session,
        city_id: int,
        start_year: int,
        end_year: int
    ) -> List[TrendData]:
        from sqlalchemy import extract
        
        records = db.query(
            extract('year', HistoricalWeather.record_date).label('year'),
            func.avg(HistoricalWeather.avg_temperature).label('avg_temp'),
            func.avg(HistoricalWeather.humidity).label('avg_humidity'),
            func.sum(HistoricalWeather.precipitation).label('total_precip'),
            func.avg(HistoricalWeather.wind_speed).label('avg_wind')
        ).filter(
            HistoricalWeather.city_id == city_id,
            extract('year', HistoricalWeather.record_date).between(start_year, end_year)
        ).group_by(
            extract('year', HistoricalWeather.record_date)
        ).order_by('year').all()
        
        return [
            TrendData(
                date=date(int(r.year), 1, 1),
                temperature=round(r.avg_temp, 1) if r.avg_temp else None,
                humidity=int(r.avg_humidity) if r.avg_humidity else None,
                precipitation=round(r.total_precip, 1) if r.total_precip else 0,
                wind_speed=round(r.avg_wind, 1) if r.avg_wind else None
            )
            for r in records
        ]

    @staticmethod
    def compare_cities(
        db: Session,
        city_ids: List[int],
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> List[CityComparison]:
        comparisons = []
        
        for city_id in city_ids:
            city = db.query(City).filter(City.id == city_id).first()
            if not city:
                continue
            
            stats = DataAnalysisService.get_statistics(db, city_id, start_date, end_date)
            
            comparisons.append(CityComparison(
                city_name=city.city_name,
                avg_temperature=stats.avg_temperature,
                max_temperature=stats.max_temperature,
                min_temperature=stats.min_temperature,
                avg_humidity=stats.avg_humidity,
                total_precipitation=stats.total_precipitation
            ))
        
        return comparisons

    @staticmethod
    def get_correlation(
        db: Session,
        city_id: int,
        x_metric: str,
        y_metric: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Tuple[List[CorrelationData], float]:
        query = db.query(HistoricalWeather).filter(HistoricalWeather.city_id == city_id)
        
        if start_date:
            query = query.filter(HistoricalWeather.record_date >= start_date)
        if end_date:
            query = query.filter(HistoricalWeather.record_date <= end_date)
        
        records = query.all()
        
        x_values = []
        y_values = []
        correlation_data = []
        
        metric_mapping = {
            'temperature': lambda r: r.avg_temperature,
            'humidity': lambda r: r.humidity,
            'wind_speed': lambda r: r.wind_speed,
            'pressure': lambda r: r.pressure,
            'precipitation': lambda r: r.precipitation
        }
        
        x_func = metric_mapping.get(x_metric, lambda r: r.avg_temperature)
        y_func = metric_mapping.get(y_metric, lambda r: r.humidity)
        
        for r in records:
            x_val = x_func(r)
            y_val = y_func(r)
            
            if x_val is not None and y_val is not None:
                x_values.append(x_val)
                y_values.append(y_val)
                correlation_data.append(CorrelationData(
                    x_value=float(x_val),
                    y_value=float(y_val),
                    x_label=x_metric,
                    y_label=y_metric
                ))
        
        correlation = 0.0
        if len(x_values) > 1:
            try:
                correlation = float(np.corrcoef(x_values, y_values)[0][1])
            except Exception:
                pass
        
        return correlation_data, round(correlation, 4)

    @staticmethod
    def detect_anomalies(
        db: Session,
        city_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        sigma: float = 2.0
    ) -> List[Dict[str, Any]]:
        query = db.query(HistoricalWeather).filter(HistoricalWeather.city_id == city_id)
        
        if start_date:
            query = query.filter(HistoricalWeather.record_date >= start_date)
        if end_date:
            query = query.filter(HistoricalWeather.record_date <= end_date)
        
        records = query.all()
        
        if len(records) < 10:
            return []
        
        anomalies = []
        
        temps = [r.avg_temperature for r in records if r.avg_temperature is not None]
        humids = [r.humidity for r in records if r.humidity is not None]
        
        if temps:
            mean_temp = np.mean(temps)
            std_temp = np.std(temps)
            
            for r in records:
                if r.avg_temperature is not None:
                    z_score = abs(r.avg_temperature - mean_temp) / std_temp if std_temp > 0 else 0
                    if z_score > sigma:
                        anomalies.append({
                            'date': r.record_date,
                            'metric': 'temperature',
                            'value': r.avg_temperature,
                            'mean': round(mean_temp, 1),
                            'std': round(std_temp, 1),
                            'z_score': round(z_score, 2),
                            'type': '异常值'
                        })
        
        if humids:
            mean_humid = np.mean(humids)
            std_humid = np.std(humids)
            
            for r in records:
                if r.humidity is not None:
                    z_score = abs(r.humidity - mean_humid) / std_humid if std_humid > 0 else 0
                    if z_score > sigma:
                        anomalies.append({
                            'date': r.record_date,
                            'metric': 'humidity',
                            'value': r.humidity,
                            'mean': round(mean_humid, 1),
                            'std': round(std_humid, 1),
                            'z_score': round(z_score, 2),
                            'type': '异常值'
                        })
        
        return sorted(anomalies, key=lambda x: x['z_score'], reverse=True)


data_analysis_service = DataAnalysisService()


async def get_data_analysis_service() -> DataAnalysisService:
    return data_analysis_service
