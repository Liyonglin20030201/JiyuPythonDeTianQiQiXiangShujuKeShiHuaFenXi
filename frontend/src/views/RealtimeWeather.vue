<template>
  <div class="realtime-page">
    <div class="page-header flex-between">
      <div>
        <h1 class="page-title">实时天气</h1>
        <p class="page-subtitle">查看全国各城市实时天气数据</p>
      </div>
      <el-button type="primary" @click="refreshData" :loading="refreshing">
        <el-icon><Refresh /></el-icon> 刷新数据
      </el-button>
    </div>

    <div class="search-form">
      <el-row :gutter="16">
        <el-col :span="6">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索城市名称..."
            prefix-icon="Search"
            clearable
            @clear="searchCities"
            @input="handleSearchInput"
          />
        </el-col>
        <el-col :span="6">
          <el-select
            v-model="selectedCity"
            placeholder="选择城市"
            filterable
            clearable
            style="width: 100%"
            @change="fetchCityWeather"
          >
            <el-option
              v-for="city in cities"
              :key="city.id"
              :label="city.city_name"
              :value="city.id"
            />
          </el-select>
        </el-col>
        <el-col :span="12" class="text-right">
          <el-radio-group v-model="viewMode" @change="toggleViewMode">
            <el-radio-button value="grid">卡片视图</el-radio-button>
            <el-radio-button value="map">地图视图</el-radio-button>
          </el-radio-group>
        </el-col>
      </el-row>
    </div>

    <el-row v-if="selectedCityWeather" class="mb-20">
      <el-col :span="24">
        <div class="card-container">
          <div class="chart-title">{{ selectedCityWeather.city?.city_name || '城市' }} - 实时天气详情</div>
          <el-row :gutter="20">
            <el-col :span="8">
              <div class="weather-detail-item">
                <span class="label">温度</span>
                <span class="value">{{ selectedCityWeather.temperature }}℃</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="weather-detail-item">
                <span class="label">体感温度</span>
                <span class="value">{{ selectedCityWeather.feels_like || '--' }}℃</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="weather-detail-item">
                <span class="label">湿度</span>
                <span class="value">{{ selectedCityWeather.humidity }}%</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="weather-detail-item">
                <span class="label">气压</span>
                <span class="value">{{ selectedCityWeather.pressure || '--' }} hPa</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="weather-detail-item">
                <span class="label">风速</span>
                <span class="value">{{ selectedCityWeather.wind_speed || '--' }} m/s</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="weather-detail-item">
                <span class="label">风向</span>
                <span class="value">{{ selectedCityWeather.wind_direction || '--' }}</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="weather-detail-item">
                <span class="label">降水量</span>
                <span class="value">{{ selectedCityWeather.precipitation || 0 }} mm</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="weather-detail-item">
                <span class="label">能见度</span>
                <span class="value">{{ selectedCityWeather.visibility ? (selectedCityWeather.visibility / 1000).toFixed(1) : '--' }} km</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="weather-detail-item">
                <span class="label">天气状况</span>
                <span class="value">{{ selectedCityWeather.weather_description || '晴' }}</span>
              </div>
            </el-col>
          </el-row>
          <div class="update-time">
            数据更新时间: {{ formatTime(selectedCityWeather.observation_time) }}
          </div>
        </div>
      </el-col>
    </el-row>

    <div v-loading="loading" v-if="viewMode === 'grid'" class="weather-grid">
      <div
        v-for="weather in weatherList"
        :key="weather.id"
        class="weather-card"
        @click="showCityDetail(weather)"
      >
        <div class="city-name">{{ weather.city?.city_name || '未知' }}</div>
        <div class="temperature">{{ weather.temperature }}℃</div>
        <div class="weather-desc">{{ weather.weather_description || '晴' }}</div>
        <div class="weather-details">
          <span><el-icon><Moisture /></el-icon> {{ weather.humidity }}%</span>
          <span><el-icon><WindPower /></el-icon> {{ weather.wind_speed || 0 }} m/s</span>
        </div>
      </div>
    </div>

    <div v-else class="card-container" style="height: 600px;">
      <div class="chart-title">全国气象地图</div>
      <div ref="mapChartRef" class="map-chart"></div>
    </div>

    <div v-if="viewMode === 'grid' && !loading && weatherList.length === 0" class="empty-container">
      <el-empty description="暂无天气数据" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { weatherApi, cityApi } from '@/api/modules'
import * as echarts from 'echarts'
import dayjs from 'dayjs'

const loading = ref(false)
const refreshing = ref(false)
const searchKeyword = ref('')
const selectedCity = ref(null)
const viewMode = ref('grid')
const cities = ref([])
const weatherList = ref([])
const mapData = ref([])
const selectedCityWeather = ref(null)
const mapChartRef = ref(null)
let mapChart = null

const fetchCities = async () => {
  try {
    const res = await cityApi.getCities({ limit: 1000 })
    cities.value = res.data
  } catch (error) {
    console.error(error)
  }
}

const fetchWeatherList = async () => {
  loading.value = true
  try {
    const res = await weatherApi.getAllRealtime({ limit: 1000 })
    weatherList.value = res.data
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const fetchCityWeather = async () => {
  if (!selectedCity.value) {
    selectedCityWeather.value = null
    return
  }
  try {
    const res = await weatherApi.getRealtimeByCity(selectedCity.value)
    selectedCityWeather.value = res.data
  } catch (error) {
    console.error(error)
  }
}

const refreshData = async () => {
  refreshing.value = true
  try {
    await fetchWeatherList()
    ElMessage.success('数据已刷新')
  } catch (error) {
    ElMessage.error('刷新失败')
  } finally {
    refreshing.value = false
  }
}

const handleSearchInput = (value) => {
  if (value.length > 0) {
    searchCities()
  }
}

const searchCities = async () => {
  if (!searchKeyword.value) {
    fetchWeatherList()
    return
  }
  loading.value = true
  try {
    const res = await cityApi.searchCities(searchKeyword.value)
    const searchCityIds = res.data.map(c => c.id)
    weatherList.value = weatherList.value.filter(w => searchCityIds.includes(w.city_id))
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const showCityDetail = (weather) => {
  selectedCity.value = weather.city_id
  selectedCityWeather.value = weather
}

const formatTime = (time) => {
  return dayjs(time).format('YYYY-MM-DD HH:mm:ss')
}

const initMapChart = async () => {
  try {
    const res = await weatherApi.getWeatherMap()
    mapData.value = res.data

    mapChart = echarts.init(mapChartRef.value)
    
    const citiesGeo = {
      '北京': [116.46, 39.92],
      '上海': [121.48, 31.22],
      '广州': [113.23, 23.16],
      '深圳': [114.07, 22.62],
      '成都': [104.06, 30.67],
      '杭州': [120.19, 30.26],
      '武汉': [114.31, 30.52],
      '南京': [118.78, 32.04],
      '西安': [108.95, 34.27],
      '重庆': [106.54, 29.59],
      '天津': [117.2, 39.13],
      '苏州': [120.62, 31.32],
      '郑州': [113.65, 34.76],
      '长沙': [112.94, 28.23],
      '东莞': [113.75, 23.04],
      '青岛': [120.33, 36.07],
      '沈阳': [123.38, 41.8],
      '宁波': [121.56, 29.86],
      '昆明': [102.73, 25.04],
      '大连': [121.62, 38.92]
    }

    const data = mapData.value.map(item => ({
      name: item.city_name,
      value: [item.longitude, item.latitude, item.temperature, item.humidity],
      temperature: item.temperature,
      humidity: item.humidity,
      weather: item.weather_description
    }))

    const option = {
      backgroundColor: '#f5f7fa',
      title: {
        text: '',
        subtext: '',
        left: 'center'
      },
      tooltip: {
        trigger: 'item',
        formatter: (params) => {
          const data = params.data
          return `<div style="font-weight: bold;">${data.name}</div>
                  <div>温度: ${data.temperature}℃</div>
                  <div>湿度: ${data.humidity}%</div>
                  <div>天气: ${data.weather || '晴'}</div>`
        }
      },
      visualMap: {
        min: -10,
        max: 40,
        calculable: true,
        left: 'left',
        top: 'bottom',
        inRange: {
          color: ['#313695', '#4575b4', '#74add1', '#abd9e9', '#e0f3f8', '#ffffbf', '#fee090', '#fdae61', '#f46d43', '#d73027', '#a50026']
        },
        text: ['高', '低'],
        textStyle: {
          color: '#333'
        }
      },
      geo: {
        map: 'china',
        roam: true,
        label: {
          show: true,
          color: '#333',
          fontSize: 10
        },
        emphasis: {
          label: {
            color: '#333'
          },
          itemStyle: {
            areaColor: '#b4e1fa'
          }
        },
        itemStyle: {
          areaColor: '#e8f4f8',
          borderColor: '#409eff'
        }
      },
      series: [
        {
          name: '气温',
          type: 'scatter',
          coordinateSystem: 'geo',
          data: data,
          symbolSize: (val) => {
            return 10 + (val[2] + 10) / 2
          },
          encode: {
            value: 2
          },
          label: {
            show: true,
            formatter: '{b}\n{c}℃',
            position: 'right',
            color: '#333',
            fontSize: 10
          },
          itemStyle: {
            color: function(params) {
              const temp = params.value[2]
              if (temp < 0) return '#313695'
              if (temp < 10) return '#4575b4'
              if (temp < 20) return '#74add1'
              if (temp < 25) return '#fee090'
              if (temp < 30) return '#fdae61'
              return '#d73027'
            }
          }
        }
      ]
    }

    const chinaJson = await registerChinaMap()
    if (chinaJson) {
      echarts.registerMap('china', chinaJson)
    }

    mapChart.setOption(option)
  } catch (error) {
    console.error('初始化地图失败:', error)
  }
}

const registerChinaMap = async () => {
  return null
}

const toggleViewMode = () => {
  if (viewMode.value === 'map') {
    setTimeout(() => {
      initMapChart()
    }, 100)
  }
}

const handleResize = () => {
  mapChart?.resize()
}

onMounted(() => {
  fetchCities()
  fetchWeatherList()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  mapChart?.dispose()
  window.removeEventListener('resize', handleResize)
})
</script>

<style lang="scss" scoped>
.realtime-page {
  height: 100%;
}

.weather-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.weather-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  padding: 24px;
  color: #fff;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  cursor: pointer;

  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 24px rgba(102, 126, 234, 0.4);
  }

  .city-name {
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 8px;
  }

  .temperature {
    font-size: 48px;
    font-weight: 700;
    margin-bottom: 8px;
  }

  .weather-desc {
    font-size: 14px;
    opacity: 0.9;
    margin-bottom: 16px;
  }

  .weather-details {
    display: flex;
    gap: 16px;
    font-size: 13px;
    opacity: 0.85;
  }
}

.weather-detail-item {
  display: flex;
  flex-direction: column;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;

  .label {
    font-size: 14px;
    color: #909399;
    margin-bottom: 8px;
  }

  .value {
    font-size: 24px;
    font-weight: 600;
    color: #303133;
  }
}

.update-time {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
  font-size: 13px;
  color: #909399;
}

.map-chart {
  height: 520px;
  width: 100%;
}
</style>
