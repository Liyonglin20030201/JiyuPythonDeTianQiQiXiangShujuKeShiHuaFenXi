# 天气气象数据可视化分析系统

基于FastAPI + Vue3 + ECharts的气象数据可视化分析系统，采用前后端分离架构。

## 系统架构

### 整体架构
- **数据层**：气象数据源接入和数据存储（MySQL数据库）
- **后端服务层**：API接口、业务逻辑和数据处理（FastAPI）
- **前端展示层**：可视化界面和交互操作（Vue3 + ECharts）
- **部署层**：项目打包、运行和上线

### 后端核心模块
1. **数据采集模块**：对接第三方气象API，获取实时、历史、预报数据
2. **数据存储模块**：MySQL数据库存储，包含城市表、实时气象表、历史气象表、预报数据表
3. **数据清洗与分析模块**：异常值处理、缺失值填充、气象指标统计、趋势分析
4. **API接口模块**：提供所有前端需要的RESTful API接口
5. **定时任务模块**：自动定时更新气象数据，自动生成日报/周报/月报
6. **用户权限模块**：用户登录注册、角色管理（管理员/普通用户）
7. **缓存模块**：Redis缓存高频查询数据
8. **系统配置模块**：气象数据源配置、系统参数管理

### 前端核心模块
1. **系统登录和主页模块**：用户登录界面、主页控制台
2. **实时气象展示模块**：城市天气卡片、地图点位标注
3. **历史气象查询模块**：按时间范围查询、Excel导出
4. **气象可视化分析模块**：趋势图、对比图、热力图、玫瑰图、散点图
5. **系统管理模块**：城市管理、用户管理、系统配置

## 技术栈

### 后端
- **FastAPI**: Web框架
- **SQLAlchemy**: ORM框架
- **MySQL**: 关系型数据库
- **Redis**: 缓存数据库
- **APScheduler**: 定时任务
- **Pydantic**: 数据验证
- **Python-JOSE**: JWT认证
- **Pandas/Numpy**: 数据处理分析

### 前端
- **Vue3**: 前端框架（组合式API）
- **Vue Router**: 路由管理
- **Pinia**: 状态管理
- **Element Plus**: UI组件库
- **ECharts**: 图表可视化
- **Axios**: HTTP请求
- **Day.js**: 日期处理
- **XLSX**: Excel导出

## 项目结构

```
JiyuPythonDeTianQiQiXiangShujuKeShiHuaFenXi/
├── backend/                    # 后端项目
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # 主入口
│   │   ├── config.py          # 配置文件
│   │   ├── database.py        # 数据库模型和连接
│   │   ├── schemas.py         # Pydantic模型
│   │   ├── auth.py            # 认证模块
│   │   ├── cache.py           # 缓存模块
│   │   ├── data_collection.py # 数据采集模块
│   │   ├── data_analysis.py   # 数据分析模块
│   │   ├── scheduler.py       # 定时任务模块
│   │   ├── logger_service.py  # 日志服务
│   │   └── routers/           # API路由
│   │       ├── __init__.py
│   │       ├── auth.py        # 认证接口
│   │       ├── cities.py      # 城市管理接口
│   │       ├── weather.py     # 实时天气接口
│   │       ├── history.py     # 历史数据接口
│   │       ├── analysis.py    # 数据分析接口
│   │       ├── reports.py     # 报表接口
│   │       ├── admin.py       # 系统管理接口
│   │       └── forecast.py    # 天气预报接口
│   ├── requirements.txt       # Python依赖
│   └── .env.example           # 环境变量示例
│
└── frontend/                   # 前端项目
    ├── src/
    │   ├── main.js            # 主入口
    │   ├── App.vue            # 根组件
    │   ├── router/            # 路由配置
    │   ├── stores/            # 状态管理
    │   ├── api/               # API接口
    │   ├── layouts/           # 布局组件
    │   ├── views/             # 页面组件
    │   └── styles/            # 样式文件
    ├── package.json           # 前端依赖
    ├── vite.config.js         # Vite配置
    └── index.html             # HTML入口
```

## 快速开始

### 环境准备

1. **安装MySQL** (版本 >= 5.7)
2. **安装Redis** (可选，用于缓存)
3. **安装Python** (版本 >= 3.9)
4. **安装Node.js** (版本 >= 16)

### 后端启动步骤

#### 1. 创建数据库
```sql
CREATE DATABASE weather_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

#### 2. 配置环境变量
```bash
cd backend
cp .env.example .env
```

编辑 `.env` 文件：
```env
DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/weather_db
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-change-in-production
WEATHER_API_KEY=your-openweathermap-api-key  # 可选，用于对接真实API
```

#### 3. 安装依赖
```bash
cd backend
pip install -r requirements.txt
```

#### 4. 启动后端服务
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端服务将在 `http://localhost:8000` 启动。

#### 5. 访问API文档
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### 前端启动步骤

#### 1. 安装依赖
```bash
cd frontend
npm install
```

#### 2. 启动开发服务器
```bash
cd frontend
npm run dev
```

前端将在 `http://localhost:3000` 启动。

#### 3. 构建生产版本
```bash
cd frontend
npm run build
```

## 默认账号

系统启动时会自动创建默认管理员账号：
- 用户名: `admin`
- 密码: `admin123`
- 角色: 管理员

## 数据库表结构

### 主要数据表

1. **users** (用户表)
   - 字段: id, username, email, hashed_password, role, is_active, created_at

2. **cities** (城市表)
   - 字段: id, city_name, city_code, province, country, longitude, latitude, is_hot

3. **realtime_weathers** (实时气象表)
   - 字段: id, city_id, temperature, feels_like, humidity, pressure, wind_speed, wind_direction, precipitation, visibility, weather_description, observation_time

4. **historical_weathers** (历史气象表)
   - 字段: id, city_id, record_date, max_temperature, min_temperature, avg_temperature, humidity, pressure, wind_speed, wind_direction, precipitation, visibility

5. **forecast_weathers** (预报数据表)
   - 字段: id, city_id, forecast_date, forecast_time, max_temperature, min_temperature, temperature, humidity, pressure, wind_speed, wind_direction, precipitation, weather_description

6. **daily_reports** (日报表)
   - 字段: id, report_date, city_count, avg_temperature, max_temperature, min_temperature, avg_humidity, total_precipitation

7. **weekly_reports** (周报表)
8. **monthly_reports** (月报表)
9. **system_logs** (系统日志表)

## API接口说明

### 认证接口
- `POST /auth/register` - 用户注册
- `POST /auth/login` - 用户登录
- `GET /auth/me` - 获取当前用户信息

### 城市管理接口
- `GET /cities/` - 获取城市列表
- `POST /cities/` - 添加城市
- `PUT /cities/{city_id}` - 更新城市
- `DELETE /cities/{city_id}` - 删除城市

### 实时天气接口
- `GET /weather/realtime` - 获取所有实时天气
- `GET /weather/realtime/{city_id}` - 获取指定城市实时天气
- `GET /weather/map` - 获取气象地图数据
- `GET /weather/hot` - 获取热门城市天气
- `GET /weather/stats` - 获取天气统计

### 历史数据接口
- `GET /history/{city_id}` - 获取历史数据列表
- `GET /history/{city_id}/statistics` - 获取历史统计
- `GET /history/{city_id}/trend/daily` - 日趋势分析
- `GET /history/{city_id}/trend/monthly` - 月趋势分析
- `GET /history/{city_id}/trend/yearly` - 年趋势分析
- `GET /history/export/{city_id}` - 导出Excel

### 数据分析接口
- `POST /analysis/compare` - 城市对比分析
- `GET /analysis/correlation` - 相关性分析
- `GET /analysis/wind/{city_id}` - 风向风速分析

### 报表接口
- `GET /reports/daily` - 获取日报表
- `GET /reports/weekly` - 获取周报表
- `GET /reports/monthly` - 获取月报表

### 系统管理接口
- `POST /admin/refresh/realtime` - 刷新实时天气
- `POST /admin/cache/clear` - 清除缓存
- `GET /admin/logs` - 获取系统日志
- `GET /admin/system/info` - 获取系统信息

## 功能特性

### 基础功能
- ✅ 全国城市实时天气查询
- ✅ 历史气象数据查询与导出（Excel）
- ✅ 定时自动更新气象数据
- ✅ 多维度可视化图表展示

### 分析功能
- ✅ 单个城市气象趋势分析（日/月/年）
- ✅ 多城市气象数据对比
- ✅ 气象指标统计（平均/最大/最小）
- ✅ 异常数据检测

### 可视化功能
- ✅ 气温/湿度/降水/风速趋势折线图
- ✅ 城市对比柱状图
- ✅ 风向风速玫瑰图
- ✅ 指标相关性散点图
- ✅ 气象地图点位标注

### 管理功能
- ✅ 用户角色权限控制（管理员/普通用户）
- ✅ 城市管理（增删改查）
- ✅ 用户管理（角色分配、禁用/启用）
- ✅ 系统配置（缓存管理、日志查看）
- ✅ 定时任务管理

## 注意事项

1. **气象API对接**: 系统默认使用模拟数据。如需对接真实API，请在 `.env` 中配置 `WEATHER_API_KEY`（支持OpenWeatherMap）
2. **Redis缓存**: 如不使用Redis，可在配置中注释 `REDIS_URL`，缓存功能将自动禁用
3. **定时任务**: 定时任务默认每30分钟更新一次实时天气，可在 `scheduler.py` 中修改间隔
4. **初始化数据**: 系统启动时会自动创建20个示例城市数据，可在 `main.py` 中修改

## 部署建议

### 生产环境配置

1. **后端部署**
   - 使用 Gunicorn + Uvicorn 部署
   - 配置 Nginx 反向代理
   - 启用 HTTPS

2. **前端部署**
   - 执行 `npm run build` 构建静态文件
   - 使用 Nginx 托管静态资源

3. **数据库优化**
   - 为常用查询字段创建索引
   - 定期清理过期数据
   - 配置主从复制

4. **缓存配置**
   - 使用 Redis 集群
   - 合理设置缓存过期时间
   - 实现缓存预热策略

## License

MIT License
