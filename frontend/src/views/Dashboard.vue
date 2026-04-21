<template>
  <div class="dashboard-page">
    <div class="page-header">
      <h1 class="page-title">仪表盘</h1>
      <p class="page-subtitle">全国气象数据概览</p>
    </div>

    <el-row :gutter="20" class="mb-20">
      <el-col :span="6">
        <div class="stat-card blue">
          <div class="stat-value">{{ statsData.cityCount || 0 }}</div>
          <div class="stat-label">监控城市数</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card green">
          <div class="stat-value">{{ statsData.avgTemperature !== null ? statsData.avgTemperature + '℃' : '--' }}</div>
          <div class="stat-label">全国平均气温</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card orange">
          <div class="stat-value">{{ statsData.maxTemperature !== null ? statsData.maxTemperature + '℃' : '--' }}</div>
          <div class="stat-label">最高气温</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card purple">
          <div class="stat-value">{{ statsData.minTemperature !== null ? statsData.minTemperature + '℃' : '--' }}</div>
          <div class="stat-label">最低气温</div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :span="16">
        <div class="card-container">
          <div class="chart-title">热门城市实时天气</div>
          <div v-loading="loading" class="hot-cities-grid">
            <div
              v-for="city in hotCities"
              :key="city.id"
              class="weather-card"
            >
              <div class="city-name">{{ city.city?.city_name || '未知城市' }}</div>
              <div class="temperature">{{ city.temperature }}℃</div>
              <div class="weather-desc">{{ city.weather_description || '晴' }}</div>
              <div class="weather-details">
                <span><el-icon><Moisture /></el-icon> {{ city.humidity }}%</span>
                <span><el-icon><WindPower /></el-icon> {{ city.wind_speed || 0 }} m/s</span>
              </div>
            </div>
          </div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="card-container" style="height: 100%;">
          <div class="chart-title">全国气温统计</div>
          <div ref="tempChartRef" class="chart-box"></div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt-20">
      <el-col :span="12">
        <div class="card-container">
          <div class="chart-title">气温趋势图</div>
          <div ref="trendChartRef" class="chart-box"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="card-container">
          <div class="chart-title">湿度分布图</div>
          <div ref="humidityChartRef" class="chart-box"></div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { weatherApi } from '@/api/modules'
import * as echarts from 'echarts'

const loading = ref(false)
const statsData = ref({
  cityCount: 0,
  avgTemperature: null,
  maxTemperature: null,
  minTemperature: null,
  avgHumidity: null
})
const hotCities = ref([])

const tempChartRef = ref(null)
const trendChartRef = ref(null)
const humidityChartRef = ref(null)

let tempChart = null
let trendChart = null
let humidityChart = null

const fetchStats = async () => {
  try {
    const res = await weatherApi.getWeatherStats()
    statsData.value = {
      cityCount: res.data.city_count,
      avgTemperature: res.data.avg_temperature,
      maxTemperature: res.data.max_temperature,
      minTemperature: res.data.min_temperature,
      avgHumidity: res.data.avg_humidity
    }
  } catch (error) {
    console.error(error)
  }
}

const fetchHotCities = async () => {
  loading.value = true
  try {
    const res = await weatherApi.getHotCitiesWeather()
    hotCities.value = res.data
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const initTempChart = () => {
  tempChart = echarts.init(tempChartRef.value)
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['北京', '上海', '广州', '深圳', '成都', '杭州'],
      axisLabel: { interval: 0 }
    },
    yAxis: {
      type: 'value',
      name: '温度(℃)'
    },
    series: [
      {
        name: '最高温度',
        type: 'bar',
        data: [28, 32, 35, 34, 26, 30],
        itemStyle: { color: '#f56c6c' }
      },
      {
        name: '最低温度',
        type: 'bar',
        data: [18, 22, 25, 24, 16, 20],
        itemStyle: { color: '#409eff' }
      }
    ]
  }
  tempChart.setOption(option)
}

const initTrendChart = () => {
  trendChart = echarts.init(trendChartRef.value)
  const days = []
  const temps = []
  const now = new Date()
  for (let i = 6; i >= 0; i--) {
    const d = new Date(now)
    d.setDate(d.getDate() - i)
    days.push(`${d.getMonth() + 1}/${d.getDate()}`)
    temps.push(Math.round(20 + Math.random() * 15))
  }

  const option = {
    tooltip: {
      trigger: 'axis'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: days
    },
    yAxis: {
      type: 'value',
      name: '温度(℃)'
    },
    series: [
      {
        name: '平均气温',
        type: 'line',
        smooth: true,
        data: temps,
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
            { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
          ])
        },
        lineStyle: { color: '#409eff', width: 2 }
      }
    ]
  }
  trendChart.setOption(option)
}

const initHumidityChart = () => {
  humidityChart = echarts.init(humidityChartRef.value)
  const option = {
    tooltip: {
      trigger: 'item'
    },
    series: [
      {
        name: '湿度分布',
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: true,
          formatter: '{b}: {c}%'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold'
          }
        },
        data: [
          { value: 40, name: '30-50%', itemStyle: { color: '#67c23a' } },
          { value: 35, name: '50-70%', itemStyle: { color: '#409eff' } },
          { value: 20, name: '70-90%', itemStyle: { color: '#e6a23c' } },
          { value: 5, name: '>90%', itemStyle: { color: '#f56c6c' } }
        ]
      }
    ]
  }
  humidityChart.setOption(option)
}

const handleResize = () => {
  tempChart?.resize()
  trendChart?.resize()
  humidityChart?.resize()
}

onMounted(() => {
  fetchStats()
  fetchHotCities()
  setTimeout(() => {
    initTempChart()
    initTrendChart()
    initHumidityChart()
  }, 100)
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  tempChart?.dispose()
  trendChart?.dispose()
  humidityChart?.dispose()
  window.removeEventListener('resize', handleResize)
})
</script>

<style lang="scss" scoped>
.dashboard-page {
  height: 100%;
}

.hot-cities-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.chart-box {
  height: 300px;
  width: 100%;
}

@media screen and (max-width: 1400px) {
  .hot-cities-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
