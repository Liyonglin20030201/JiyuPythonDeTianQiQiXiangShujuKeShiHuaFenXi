import httpx
from typing import Optional, Dict, Any, List
from datetime import datetime
import json
from app.config import settings


class WeatherAPIService:
    def __init__(self):
        self.api_key = settings.WEATHER_API_KEY
        self.base_url = settings.WEATHER_API_BASE_URL

    async def get_current_weather_by_city(
        self,
        city_name: str,
        country_code: str = "CN"
    ) -> Optional[Dict[str, Any]]:
        if not self.api_key:
            return self._get_mock_current_weather(city_name)

        url = f"{self.base_url}/weather"
        params = {
            "q": f"{city_name},{country_code}",
            "appid": self.api_key,
            "units": "metric",
            "lang": "zh_cn"
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, params=params, timeout=10.0)
                if response.status_code == 200:
                    return self._parse_current_weather(response.json())
            except Exception:
                pass
        return None

    async def get_current_weather_by_coords(
        self,
        lat: float,
        lon: float
    ) -> Optional[Dict[str, Any]]:
        if not self.api_key:
            return self._get_mock_current_weather(f"({lat},{lon})")

        url = f"{self.base_url}/weather"
        params = {
            "lat": lat,
            "lon": lon,
            "appid": self.api_key,
            "units": "metric",
            "lang": "zh_cn"
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, params=params, timeout=10.0)
                if response.status_code == 200:
                    return self._parse_current_weather(response.json())
            except Exception:
                pass
        return None

    async def get_forecast_by_city(
        self,
        city_name: str,
        country_code: str = "CN"
    ) -> Optional[List[Dict[str, Any]]]:
        if not self.api_key:
            return self._get_mock_forecast()

        url = f"{self.base_url}/forecast"
        params = {
            "q": f"{city_name},{country_code}",
            "appid": self.api_key,
            "units": "metric",
            "lang": "zh_cn"
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, params=params, timeout=10.0)
                if response.status_code == 200:
                    return self._parse_forecast(response.json())
            except Exception:
                pass
        return None

    def _parse_current_weather(self, data: Dict[str, Any]) -> Dict[str, Any]:
        main = data.get("main", {})
        wind = data.get("wind", {})
        weather = data.get("weather", [{}])[0]
        clouds = data.get("clouds", {})
        rain = data.get("rain", {})

        return {
            "temperature": main.get("temp"),
            "feels_like": main.get("feels_like"),
            "humidity": main.get("humidity"),
            "pressure": main.get("pressure"),
            "wind_speed": wind.get("speed"),
            "wind_direction": self._deg_to_direction(wind.get("deg", 0)),
            "wind_degree": wind.get("deg"),
            "precipitation": rain.get("1h", 0) if rain else 0,
            "visibility": data.get("visibility"),
            "weather_description": weather.get("description"),
            "weather_icon": weather.get("icon"),
            "cloudiness": clouds.get("all"),
            "observation_time": datetime.fromtimestamp(data.get("dt")).isoformat()
        }

    def _parse_forecast(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        forecasts = []
        for item in data.get("list", []):
            main = item.get("main", {})
            wind = item.get("wind", {})
            weather = item.get("weather", [{}])[0]
            rain = item.get("rain", {})

            forecast = {
                "forecast_time": item.get("dt_txt"),
                "temperature": main.get("temp"),
                "feels_like": main.get("feels_like"),
                "humidity": main.get("humidity"),
                "pressure": main.get("pressure"),
                "wind_speed": wind.get("speed"),
                "wind_direction": self._deg_to_direction(wind.get("deg", 0)),
                "wind_degree": wind.get("deg"),
                "precipitation": rain.get("3h", 0) if rain else 0,
                "weather_description": weather.get("description"),
                "weather_icon": weather.get("icon")
            }
            forecasts.append(forecast)
        return forecasts

    def _deg_to_direction(self, deg: int) -> str:
        directions = ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]
        idx = round(deg / 45) % 8
        return directions[idx]

    def _get_mock_current_weather(self, city_name: str) -> Dict[str, Any]:
        import random
        base_temp = random.uniform(10, 30)
        return {
            "temperature": round(base_temp, 1),
            "feels_like": round(base_temp + random.uniform(-2, 2), 1),
            "humidity": random.randint(30, 80),
            "pressure": random.uniform(1000, 1025),
            "wind_speed": round(random.uniform(1, 10), 1),
            "wind_direction": random.choice(["北", "东北", "东", "东南", "南", "西南", "西", "西北"]),
            "wind_degree": random.randint(0, 359),
            "precipitation": round(random.uniform(0, 5), 1),
            "visibility": random.uniform(5000, 10000),
            "weather_description": random.choice(["晴", "多云", "阴", "小雨", "中雨"]),
            "weather_icon": "01d",
            "cloudiness": random.randint(0, 100),
            "observation_time": datetime.now().isoformat()
        }

    def _get_mock_forecast(self) -> List[Dict[str, Any]]:
        import random
        from datetime import datetime, timedelta

        forecasts = []
        base_temp = random.uniform(15, 25)

        for i in range(5):
            forecast_time = datetime.now() + timedelta(days=i)
            forecast = {
                "forecast_time": forecast_time.isoformat(),
                "temperature": round(base_temp + random.uniform(-5, 5), 1),
                "feels_like": round(base_temp + random.uniform(-7, 3), 1),
                "humidity": random.randint(40, 70),
                "pressure": random.uniform(1005, 1020),
                "wind_speed": round(random.uniform(2, 8), 1),
                "wind_direction": random.choice(["北", "东北", "东", "东南"]),
                "wind_degree": random.randint(0, 180),
                "precipitation": round(random.uniform(0, 10), 1),
                "weather_description": random.choice(["晴", "多云", "阴", "小雨"]),
                "weather_icon": "01d"
            }
            forecasts.append(forecast)
        return forecasts


weather_api_service = WeatherAPIService()


async def get_weather_api_service() -> WeatherAPIService:
    return weather_api_service
