<template>
  <div class="history-page">
    <div class="page-header">
      <h1 class="page-title">历史查询</h1>
      <p class="page-subtitle">查询和导出历史气象数据</p>
    </div>

    <div class="search-form">
      <el-form :model="searchForm" inline label-width="80px">
        <el-form-item label="选择城市">
          <el-select
            v-model="searchForm.cityId"
            placeholder="请选择城市"
            filterable
            style="width: 200px"
          >
            <el-option
              v-for="city in cities"
              :key="city.id"
              :label="city.city_name"
              :value="city.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="searchForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            style="width: 280px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch" :loading="loading">
            <el-icon><Search /></el-icon> 查询
          </el-button>
          <el-button @click="resetSearch">重置</el-button>
          <el-button
            type="success"
            @click="handleExport"
            :disabled="!searchForm.cityId"
          >
            <el-icon><Download /></el-icon> 导出Excel
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <el-row :gutter="20" class="mb-20" v-if="statisticsData">
      <el-col :span="6">
        <div class="stat-card blue">
          <div class="stat-value">{{ statisticsData.avg_temperature !== null ? statisticsData.avg_temperature + '℃' : '--' }}</div>
          <div class="stat-label">平均气温</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card green">
          <div class="stat-value">{{ statisticsData.max_temperature !== null ? statisticsData.max_temperature + '℃' : '--' }}</div>
          <div class="stat-label">最高气温</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card orange">
          <div class="stat-value">{{ statisticsData.min_temperature !== null ? statisticsData.min_temperature + '℃' : '--' }}</div>
          <div class="stat-label">最低气温</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card purple">
          <div class="stat-value">{{ statisticsData.total_precipitation !== null ? statisticsData.total_precipitation + ' mm' : '--' }}</div>
          <div class="stat-label">总降水量</div>
        </div>
      </el-col>
    </el-row>

    <div class="card-container">
      <div class="flex-between mb-16">
        <div class="chart-title">历史数据列表</div>
        <div>
          <el-radio-group v-model="trendType" size="small" @change="fetchTrendData">
            <el-radio-button value="temperature">气温趋势</el-radio-button>
            <el-radio-button value="humidity">湿度趋势</el-radio-button>
            <el-radio-button value="precipitation">降水趋势</el-radio-button>
          </el-radio-group>
        </div>
      </div>

      <el-tabs v-model="activeTab">
        <el-tab-pane label="数据表格" name="table">
          <div class="table-container">
            <el-table
              v-loading="loading"
              :data="tableData"
              border
              stripe
              style="width: 100%"
            >
              <el-table-column prop="record_date" label="日期" width="120" />
              <el-table-column prop="max_temperature" label="最高温(℃)" width="100" />
              <el-table-column prop="min_temperature" label="最低温(℃)" width="100" />
              <el-table-column prop="avg_temperature" label="平均温(℃)" width="100" />
              <el-table-column prop="humidity" label="湿度(%)" width="100" />
              <el-table-column prop="pressure" label="气压(hPa)" width="100" />
              <el-table-column prop="wind_speed" label="风速(m/s)" width="100" />
              <el-table-column prop="wind_direction" label="风向" width="80" />
              <el-table-column prop="precipitation" label="降水量(mm)" width="100" />
              <el-table-column prop="weather_description" label="天气状况" min-width="120" />
            </el-table>
          </div>

          <div class="pagination-container">
            <el-pagination
              v-model:current-page="pagination.page"
              v-model:page-size="pagination.pageSize"
              :page-sizes="[10, 20, 50, 100]"
              :total="pagination.total"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="handlePageChange"
              @current-change="handlePageChange"
            />
          </div>
        </el-tab-pane>

        <el-tab-pane label="趋势图表" name="chart">
          <div ref="trendChartRef" class="trend-chart"></div>
        </el-tab-pane>

        <el-tab-pane label="异常检测" name="anomalies">
          <div v-loading="anomaliesLoading" class="anomalies-container">
            <div v-if="anomalies.length === 0" class="empty-container">
              <el-empty description="暂无异常数据" />
            </div>
            <el-table v-else :data="anomalies" border stripe>
              <el-table-column prop="date" label="日期" width="120" />
              <el-table-column prop="metric" label="指标" width="100">
                <template #default="{ row }">
                  <el-tag :type="row.metric === 'temperature' ? 'danger' : 'warning'">
                    {{ row.metric === 'temperature' ? '气温' : '湿度' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="value" label="实际值" width="100" />
              <el-table-column prop="mean" label="平均值" width="100" />
              <el-table-column prop="std" label="标准差" width="100" />
              <el-table-column prop="z_score" label="Z值" width="100">
                <template #default="{ row }">
                  <span style="color: #f56c6c; font-weight: bold;">{{ row.z_score }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="type" label="类型" width="100" />
            </el-table>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, watch, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { historyApi, cityApi } from '@/api/modules'
import * as echarts from 'echarts'

const loading = ref(false)
const anomaliesLoading = ref(false)
const cities = ref([])
const tableData = ref([])
const statisticsData = ref(null)
const trendData = ref([])
const anomalies = ref([])
const activeTab = ref('table')
const trendType = ref('temperature')
const trendChartRef = ref(null)
let trendChart = null

const searchForm = reactive({
  cityId: null,
  dateRange: []
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const fetchCities = async () => {
  try {
    const res = await cityApi.getCities({ limit: 1000 })
    cities.value = res.data
  } catch (error) {
    console.error(error)
  }
}

const handleSearch = async () => {
  if (!searchForm.cityId) {
    ElMessage.warning('请选择城市')
    return
  }
  loading.value = true
  pagination.page = 1

  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize
    }
    if (searchForm.dateRange && searchForm.dateRange.length === 2) {
      params.start_date = searchForm.dateRange[0]
      params.end_date = searchForm.dateRange[1]
    }

    const [historyRes, statsRes] = await Promise.all([
      historyApi.getHistory(searchForm.cityId, params),
      historyApi.getStatistics(searchForm.cityId, params)
    ])

    tableData.value = historyRes.data.items
    pagination.total = historyRes.data.total
    statisticsData.value = statsRes.data

    fetchTrendData()
    fetchAnomalies()
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const fetchTrendData = async () => {
  if (!searchForm.cityId) return

  try {
    const params = {}
    if (searchForm.dateRange && searchForm.dateRange.length === 2) {
      params.start_date = searchForm.dateRange[0]
      params.end_date = searchForm.dateRange[1]
    }

    const res = await historyApi.getHistory(searchForm.cityId, { ...params, page_size: 1000 })
    trendData.value = res.data.items
    renderTrendChart()
  } catch (error) {
    console.error(error)
  }
}

const fetchAnomalies = async () => {
  if (!searchForm.cityId) return

  anomaliesLoading.value = true
  try {
    const params = { sigma: 2.0 }
    if (searchForm.dateRange && searchForm.dateRange.length === 2) {
      params.start_date = searchForm.dateRange[0]
      params.end_date = searchForm.dateRange[1]
    }

    const res = await historyApi.getAnomalies(searchForm.cityId, params)
    anomalies.value = res.data
  } catch (error) {
    console.error(error)
  } finally {
    anomaliesLoading.value = false
  }
}

const renderTrendChart = () => {
  if (!trendChartRef.value) return

  if (!trendChart) {
    trendChart = echarts.init(trendChartRef.value)
  }

  const dates = trendData.value.map(item => item.record_date)
  
  let yData, name, color
  if (trendType.value === 'temperature') {
    yData = trendData.value.map(item => item.avg_temperature)
    name = '平均气温'
    color = '#f56c6c'
  } else if (trendType.value === 'humidity') {
    yData = trendData.value.map(item => item.humidity)
    name = '湿度'
    color = '#409eff'
  } else {
    yData = trendData.value.map(item => item.precipitation)
    name = '降水量'
    color = '#67c23a'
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
      data: dates,
      axisLabel: {
        rotate: 45,
        interval: Math.floor(dates.length / 10)
      }
    },
    yAxis: {
      type: 'value',
      name: trendType.value === 'temperature' ? '温度(℃)' : (trendType.value === 'humidity' ? '湿度(%)' : '降水量(mm)')
    },
    series: [
      {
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
      }
    ]
  }

  trendChart.setOption(option)
}

const handlePageChange = () => {
  handleSearch()
}

const resetSearch = () => {
  searchForm.cityId = null
  searchForm.dateRange = []
  tableData.value = []
  statisticsData.value = null
  anomalies.value = []
}

const handleExport = async () => {
  if (!searchForm.cityId) {
    ElMessage.warning('请选择城市')
    return
  }

  const params = { format: 'excel' }
  if (searchForm.dateRange && searchForm.dateRange.length === 2) {
    params.start_date = searchForm.dateRange[0]
    params.end_date = searchForm.dateRange[1]
  }

  try {
    const res = await historyApi.exportData(searchForm.cityId, params)
    const blob = new Blob([res.data], {
      type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `历史天气数据_${Date.now()}.xlsx`
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

const handleResize = () => {
  trendChart?.resize()
}

watch(activeTab, (newVal) => {
  if (newVal === 'chart') {
    setTimeout(() => {
      renderTrendChart()
    }, 100)
  }
})

onMounted(() => {
  fetchCities()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  trendChart?.dispose()
  window.removeEventListener('resize', handleResize)
})
</script>

<style lang="scss" scoped>
.history-page {
  height: 100%;
}

.trend-chart {
  height: 400px;
  width: 100%;
}

.anomalies-container {
  min-height: 300px;
}
</style>
