from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.database import init_db, SessionLocal, User, City, UserRole
from app.auth import get_password_hash
from app.scheduler import scheduler_service
from app.cache import cache_service

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("正在初始化数据库...")
    init_db()
    
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                email="admin@weather.com",
                hashed_password=get_password_hash("admin123"),
                role=UserRole.ADMIN
            )
            db.add(admin)
        
        cities_count = db.query(City).count()
        if cities_count == 0:
            sample_cities = [
                City(city_name="北京", city_code="110000", province="北京", longitude=116.4074, latitude=39.9042, is_hot=True),
                City(city_name="上海", city_code="310000", province="上海", longitude=121.4737, latitude=31.2304, is_hot=True),
                City(city_name="广州", city_code="440100", province="广东", longitude=113.2644, latitude=23.1291, is_hot=True),
                City(city_name="深圳", city_code="440300", province="广东", longitude=114.0579, latitude=22.5431, is_hot=True),
                City(city_name="成都", city_code="510100", province="四川", longitude=104.0668, latitude=30.5728, is_hot=True),
                City(city_name="杭州", city_code="330100", province="浙江", longitude=120.1551, latitude=30.2741, is_hot=True),
                City(city_name="武汉", city_code="420100", province="湖北", longitude=114.3055, latitude=30.5931, is_hot=False),
                City(city_name="南京", city_code="320100", province="江苏", longitude=118.7969, latitude=32.0603, is_hot=False),
                City(city_name="西安", city_code="610100", province="陕西", longitude=108.9398, latitude=34.3416, is_hot=False),
                City(city_name="重庆", city_code="500000", province="重庆", longitude=106.504962, latitude=29.533155, is_hot=False),
                City(city_name="天津", city_code="120000", province="天津", longitude=117.2008, latitude=39.0842, is_hot=False),
                City(city_name="苏州", city_code="320500", province="江苏", longitude=120.6195, latitude=31.2990, is_hot=False),
                City(city_name="郑州", city_code="410100", province="河南", longitude=113.6254, latitude=34.7466, is_hot=False),
                City(city_name="长沙", city_code="430100", province="湖南", longitude=112.9388, latitude=28.2282, is_hot=False),
                City(city_name="东莞", city_code="441900", province="广东", longitude=113.7518, latitude=23.0207, is_hot=False),
                City(city_name="青岛", city_code="370200", province="山东", longitude=120.3826, latitude=36.0671, is_hot=False),
                City(city_name="沈阳", city_code="210100", province="辽宁", longitude=123.4315, latitude=41.8057, is_hot=False),
                City(city_name="宁波", city_code="330200", province="浙江", longitude=121.5440, latitude=29.8683, is_hot=False),
                City(city_name="昆明", city_code="530100", province="云南", longitude=102.7122, latitude=25.0389, is_hot=False),
                City(city_name="大连", city_code="210200", province="辽宁", longitude=121.6147, latitude=38.9140, is_hot=False),
            ]
            db.add_all(sample_cities)
        
        db.commit()
        logger.info("基础数据初始化完成")
    except Exception as e:
        logger.error(f"初始化数据失败: {str(e)}")
        db.rollback()
    finally:
        db.close()
    
    logger.info("正在启动定时任务服务...")
    await scheduler_service.start()
    
    yield
    
    logger.info("正在关闭定时任务服务...")
    await scheduler_service.stop()
    
    logger.info("正在关闭缓存连接...")
    await cache_service.close()


app = FastAPI(
    title="天气气象数据可视化分析系统",
    description="基于FastAPI的天气气象数据可视化分析系统后端API",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.routers import auth, cities, weather, history, analysis, reports, admin, forecast

app.include_router(auth.router)
app.include_router(cities.router)
app.include_router(weather.router)
app.include_router(history.router)
app.include_router(analysis.router)
app.include_router(reports.router)
app.include_router(admin.router)
app.include_router(forecast.router)


@app.get("/")
async def root():
    return {
        "name": "天气气象数据可视化分析系统",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": "now"}
