<template>
  <div class="analysis-page">
    <div class="page-header">
      <h1 class="page-title">可视化分析</h1>
      <p class="page-subtitle">多维度气象数据可视化分析</p>
    </div>

    <div class="search-form">
      <el-row :gutter="16">
        <el-col :span="8">
          <el-select
            v-model="selectedCity"
            placeholder="选择城市"
            filterable
            clearable
            style="width: 100%"
            @change="fetchAnalysisData"
          >
            <el-option
              v-for="city in cities"
              :key="city.id"
              :label="city.city_name"
              :value="city.id"
            />
          </el-select>
        </el-col>
        <el-col :span="8">
          <el-select
            v-model="trendPeriod"
            placeholder="选择时间周期"
            style="width: 100%"
            @change="fetchAnalysisData"
          >
            <el-option label="日趋势" value="daily" />
            <el-option label="月趋势" value="monthly" />
            <el-option label="年趋势" value="yearly" />
          </el-select>
        </el-col>
        <el-col :span="8" class="text-right">
          <el-button type="primary" @click="fetchAnalysisData" :loading="loading">
            <el-icon><Refresh /></el-icon> 刷新分析
          </el-button>
        </el-col>
      </el-row>
    </div>

    <el-tabs v-model="activeTab" type="card">
      <el-tab-pane label="趋势分析" name="trend">
        <el-row :gutter="20">
          <el-col :span="12">
            <div class="card-container">
              <div class="chart-title">气温趋势图</div>
              <div ref="tempTrendRef" class="chart-box"></div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="card-container">
              <div class="chart-title">湿度趋势图</div>
              <div ref="humidityTrendRef" class="chart-box"></div>
            </div>
          </el-col>
          <el-col :span="12" class="mt-20">
            <div class="card-container">
              <div class="chart-title">降水量趋势图</div>
              <div ref="precipitationTrendRef" class="chart-box"></div>
            </div>
          </el-col>
          <el-col :span="12" class="mt-20">
            <div class="card-container">
              <div class="chart-title">风速趋势图</div>
              <div ref="windTrendRef" class="chart-box"></div>
            </div>
          </el-col>
        </el-row>
      </el-tab-pane>

      <el-tab-pane label="城市对比" name="compare">
        <div class="search-form">
          <el-form :model="compareForm" inline>
            <el-form-item label="选择城市">
              <el-select
                v-model="compareForm.selectedCities"
                multiple
                filterable
                placeholder="请选择多个城市进行对比"
                style="width: 400px"
              >
                <el-option
                  v-for="city in cities"
                  :key="city.id"
                  :label="city.city_name"
                  :value="city.id"
                />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                @click="handleCompare"
                :disabled="compareForm.selectedCities.length < 2"
              >
                开始对比
              </el-button>
            </el-form-item>
          </el-form>
        </div>

        <el-row :gutter="20" v-if="compareData.length > 0">
          <el-col :span="12">
            <div class="card-container">
              <div class="chart-title">城市气温对比</div>
              <div ref="tempCompareRef" class="chart-box"></div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="card-container">
              <div class="chart-title">城市湿度对比</div>
              <div ref="humidityCompareRef" class="chart-box"></div>
            </div>
          </el-col>
          <el-col :span="12" class="mt-20">
            <div class="card-container">
              <div class="chart-title">城市降水对比</div>
              <div ref="precipitationCompareRef" class="chart-box"></div>
            </div>
          </el-col>
          <el-col :span="12" class="mt-20">
            <div class="card-container">
              <div class="chart-title">对比数据详情</div>
              <el-table :data="compareData" border stripe>
                <el-table-column prop="city_name" label="城市" />
                <el-table-column prop="avg_temperature" label="平均气温(℃)" />
                <el-table-column prop="max_temperature" label="最高气温(℃)" />
                <el-table-column prop="min_temperature" label="最低气温(℃)" />
                <el-table-column prop="avg_humidity" label="平均湿度(%)" />
                <el-table-column prop="total_precipitation" label="总降水量(mm)" />
              </el-table>
            </div>
          </el-col>
        </el-row>

        <div v-else class="card-container">
          <el-empty description="请选择至少2个城市进行对比" />
        </div>
      </el-tab-pane>

      <el-tab-pane label="相关性分析" name="correlation">
        <div class="search-form">
          <el-row :gutter="16">
            <el-col :span="6">
              <el-select
                v-model="correlationForm.xMetric"
                placeholder="X轴指标"
                style="width: 100%"
              >
                <el-option label="气温" value="temperature" />
                <el-option label="湿度" value="humidity" />
                <el-option label="风速" value="wind_speed" />
                <el-option label="气压" value="pressure" />
                <el-option label="降水量" value="precipitation" />
              </el-select>
            </el-col>
            <el-col :span="1" class="flex-center">vs</el-col>
            <el-col :span="6">
              <el-select
                v-model="correlationForm.yMetric"
                placeholder="Y轴指标"
                style="width: 100%"
              >
                <el-option label="气温" value="temperature" />
                <el-option label="湿度" value="humidity" />
                <el-option label="风速" value="wind_speed" />
                <el-option label="气压" value="pressure" />
                <el-option label="降水量" value="precipitation" />
              </el-select>
            </el-col>
            <el-col :span="8">
              <el-button type="primary" @click="handleCorrelation" :disabled="!selectedCity">
                分析相关性
              </el-button>
            </el-col>
          </el-row>
        </div>

        <el-row :gutter="20" v-if="correlationData.length > 0">
          <el-col :span="16">
            <div class="card-container">
              <div class="chart-title">相关性散点图</div>
              <div ref="correlationChartRef" class="chart-box"></div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="card-container">
              <div class="chart-title">相关性分析结果</div>
              <div class="correlation-result">
                <div class="result-item">
                  <span class="label">相关系数</span>
                  <span class="value" :style="{ color: getCorrelationColor(correlationCoefficient) }">
                    {{ correlationCoefficient }}
                  </span>
                </div>
                <div class="result-item">
                  <span class="label">相关性解释</span>
                  <span class="value interpretation">{{ correlationInterpretation }}</span>
                </div>
                <div class="result-item">
                  <span class="label">数据点数</span>
                  <span class="value">{{ correlationData.length }}</span>
                </div>
              </div>
            </div>
          </el-col>
        </el-row>
      </el-tab-pane>

      <el-tab-pane label="风向风速分析" name="wind">
        <el-row :gutter="20">
          <el-col :span="12">
            <div class="card-container">
              <div class="chart-title">风速玫瑰图</div>
              <div ref="windRoseRef" class="chart-box"></div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="card-container">
              <div class="chart-title">风向玫瑰图</div>
              <div ref="directionRoseRef" class="chart-box"></div>
            </div>
          </el-col>
        </el-row>
      </el-tab-pane>

      <el-tab-pane label="热力分布图" name="heatmap">
        <div class="card-container" style="height: 600px;">
          <div class="chart-title">全国气象热力分布</div>
          <div ref="heatmapRef" class="heatmap-chart"></div>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { cityApi, historyApi, analysisApi } from '@/api/modules'
import * as echarts from 'echarts'
import dayjs from 'dayjs'

const loading = ref(false)
const cities = ref([])
const selectedCity = ref(null)
const trendPeriod = ref('daily')
const activeTab = ref('trend')
const trendData = ref([])
const compareData = ref([])
const correlationData = ref([])
const correlationCoefficient = ref(0)
const correlationInterpretation = ref('')
const windData = ref(null)

const compareForm = reactive({
  selectedCities: []
})

const correlationForm = reactive({
  xMetric: 'temperature',
  yMetric: 'humidity'
})

const chartRefs = {
  tempTrendRef: ref(null),
  humidityTrendRef: ref(null),
  precipitationTrendRef: ref(null),
  windTrendRef: ref(null),
  tempCompareRef: ref(null),
  humidityCompareRef: ref(null),
  precipitationCompareRef: ref(null),
  correlationChartRef: ref(null),
  windRoseRef: ref(null),
  directionRoseRef: ref(null),
  heatmapRef: ref(null)
}

const charts = {}

const fetchCities = async () => {
  try {
    const res = await cityApi.getCities({ limit: 1000 })
    cities.value = res.data
  } catch (error) {
    console.error(error)
  }
}

const fetchAnalysisData = async () => {
  if (!selectedCity.value) return

  loading.value = true
  try {
    const endDate = dayjs().format('YYYY-MM-DD')
    const startDate = dayjs().subtract(30, 'day').format('YYYY-MM-DD')

    const res = await historyApi.getDailyTrend(selectedCity.value, startDate, endDate)
    trendData.value = res.data

    const windRes = await analysisApi.getWindAnalysis(selectedCity.value)
    windData.value = windRes.data

    renderAllTrendCharts()
    renderWindCharts()
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const handleCompare = async () => {
  if (compareForm.selectedCities.length < 2) {
    ElMessage.warning('请至少选择2个城市')
    return
  }

  try {
    const res = await analysisApi.compareCities(compareForm.selectedCities)
    compareData.value = res.data
    renderCompareCharts()
  } catch (error) {
    console.error(error)
  }
}

const handleCorrelation = async () => {
  if (!selectedCity.value) {
    ElMessage.warning('请选择城市')
    return
  }
  if (correlationForm.xMetric === correlationForm.yMetric) {
    ElMessage.warning('请选择不同的指标')
    return
  }

  try {
    const res = await analysisApi.getCorrelation(selectedCity.value, {
      x_metric: correlationForm.xMetric,
      y_metric: correlationForm.yMetric
    })
    correlationData.value = res.data.data
    correlationCoefficient.value = res.data.correlation_coefficient
    correlationInterpretation.value = res.data.interpretation
    renderCorrelationChart()
  } catch (error) {
    console.error(error)
  }
}

const getMetricName = (metric) => {
  const names = {
    temperature: '气温(℃)',
    humidity: '湿度(%)',
    wind_speed: '风速(m/s)',
    pressure: '气压(hPa)',
    precipitation: '降水量(mm)'
  }
  return names[metric] || metric
}

const getCorrelationColor = (coeff) => {
  const abs = Math.abs(coeff)
  if (abs > 0.7) return '#f56c6c'
  if (abs > 0.4) return '#e6a23c'
  return '#67c23a'
}

const renderAllTrendCharts = () => {
  const dates = trendData.value.map(item => item.date)
  const temps = trendData.value.map(item => item.temperature)
  const humidities = trendData.value.map(item => item.humidity)
  const precipitations = trendData.value.map(item => item.precipitation)
  const windSpeeds = trendData.value.map(item => item.wind_speed)

  renderLineChart(chartRefs.tempTrendRef.value, 'tempTrend', dates, temps, '气温(℃)', '#f56c6c')
  renderLineChart(chartRefs.humidityTrendRef.value, 'humidityTrend', dates, humidities, '湿度(%)', '#409eff')
  renderLineChart(chartRefs.precipitationTrendRef.value, 'precipitationTrend', dates, precipitations, '降水量(mm)', '#67c23a')
  renderLineChart(chartRefs.windTrendRef.value, 'windTrend', dates, windSpeeds, '风速(m/s)', '#e6a23c')
}

const renderLineChart = (el, key, xData, yData, name, color) => {
  if (!el) return

  if (!charts[key]) {
    charts[key] = echarts.init(el)
  }

  const option = {
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: xData,
      axisLabel: { rotate: 45, interval: Math.floor(xData.length / 10) }
    },
    yAxis: { type: 'value', name },
    series: [{
      name,
      type: 'line',
      smooth: true,
      data: yData,
      itemStyle: { color },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: color + '40' },
          { offset: 1, color: color + '10' }
        ])
      }
    }]
  }

  charts[key].setOption(option)
}

const renderCompareCharts = () => {
  const cityNames = compareData.value.map(item => item.city_name)
  const avgTemps = compareData.value.map(item => item.avg_temperature)
  const maxTemps = compareData.value.map(item => item.max_temperature)
  const minTemps = compareData.value.map(item => item.min_temperature)
  const avgHumidities = compareData.value.map(item => item.avg_humidity)
  const totalPrecipitations = compareData.value.map(item => item.total_precipitation)

  renderBarChart(chartRefs.tempCompareRef.value, 'tempCompare', cityNames, [
    { name: '平均气温', data: avgTemps, color: '#409eff' },
    { name: '最高气温', data: maxTemps, color: '#f56c6c' },
    { name: '最低气温', data: minTemps, color: '#67c23a' }
  ], '气温(℃)')

  renderBarChart(chartRefs.humidityCompareRef.value, 'humidityCompare', cityNames, [
    { name: '平均湿度', data: avgHumidities, color: '#409eff' }
  ], '湿度(%)')

  renderBarChart(chartRefs.precipitationCompareRef.value, 'precipitationCompare', cityNames, [
    { name: '总降水量', data: totalPrecipitations, color: '#67c23a' }
  ], '降水量(mm)')
}

const renderBarChart = (el, key, xData, seriesData, yName) => {
  if (!el) return

  if (!charts[key]) {
    charts[key] = echarts.init(el)
  }

  const series = seriesData.map(item => ({
    name: item.name,
    type: 'bar',
    data: item.data,
    itemStyle: { color: item.color }
  }))

  const option = {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: seriesData.map(item => item.name) },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: xData },
    yAxis: { type: 'value', name: yName },
    series
  }

  charts[key].setOption(option)
}

const renderCorrelationChart = () => {
  if (!chartRefs.correlationChartRef.value) return

  const key = 'correlationChart'
  if (!charts[key]) {
    charts[key] = echarts.init(chartRefs.correlationChartRef.value)
  }

  const data = correlationData.value.map(item => [item.x_value, item.y_value])

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        return `${getMetricName(correlationForm.xMetric)}: ${params.data[0]}<br/>
                ${getMetricName(correlationForm.yMetric)}: ${params.data[1]}`
      }
    },
    grid: { left: '10%', right: '10%', top: '10%', bottom: '10%' },
    xAxis: {
      type: 'value',
      name: getMetricName(correlationForm.xMetric),
      splitLine: { show: false }
    },
    yAxis: {
      type: 'value',
      name: getMetricName(correlationForm.yMetric),
      splitLine: { show: false }
    },
    series: [{
      type: 'scatter',
      data: data,
      symbolSize: 8,
      itemStyle: {
        color: '#409eff',
        opacity: 0.6
      }
    }]
  }

  charts[key].setOption(option)
}

const renderWindCharts = () => {
  if (!windData.value) return

  const directions = windData.value.directions || ['北', '东北', '东', '东南', '南', '西南', '西', '西北']
  const windRoseData = directions.map(dir => {
    const data = windData.value.wind_rose?.[dir] || []
    const total = data.reduce((sum, item) => sum + (item.count || 0), 0)
    return total
  })

  renderRoseChart(chartRefs.windRoseRef.value, 'windRose', directions, windRoseData, '风速分布')

  const directionCounts = directions.map(dir => {
    const data = windData.value.wind_rose?.[dir] || []
    return data.reduce((sum, item) => sum + (item.count || 0), 0)
  })

  renderRoseChart(chartRefs.directionRoseRef.value, 'directionRose', directions, directionCounts, '风向分布')
}

const renderRoseChart = (el, key, xData, yData, title) => {
  if (!el) return

  if (!charts[key]) {
    charts[key] = echarts.init(el)
  }

  const option = {
    title: { text: title, left: 'center' },
    tooltip: { trigger: 'item', formatter: '{b}: {c}' },
    legend: { data: xData, bottom: 0 },
    series: [{
      name: title,
      type: 'pie',
      radius: ['20%', '60%'],
      center: ['50%', '50%'],
      roseType: 'radius',
      itemStyle: {
        borderRadius: 5
      },
      label: { show: true },
      emphasis: {
        label: { show: true, fontSize: 14, fontWeight: 'bold' }
      },
      data: xData.map((name, index) => ({
        value: yData[index],
        name
      }))
    }]
  }

  charts[key].setOption(option)
}

const handleResize = () => {
  Object.values(charts).forEach(chart => chart?.resize())
}

onMounted(() => {
  fetchCities()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  Object.values(charts).forEach(chart => chart?.dispose())
  window.removeEventListener('resize', handleResize)
})
</script>

<style lang="scss" scoped>
.analysis-page {
  height: 100%;
}

.chart-box {
  height: 350px;
  width: 100%;
}

.heatmap-chart {
  height: 520px;
  width: 100%;
}

.correlation-result {
  padding: 20px 0;

  .result-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 0;
    border-bottom: 1px solid #ebeef5;

    .label {
      font-size: 14px;
      color: #909399;
    }

    .value {
      font-size: 18px;
      font-weight: 600;
      color: #303133;
    }

    .interpretation {
      font-size: 16px;
    }
  }
}
</style>
