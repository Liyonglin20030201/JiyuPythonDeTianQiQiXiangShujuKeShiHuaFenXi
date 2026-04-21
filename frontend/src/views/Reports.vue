<template>
  <div class="reports-page">
    <div class="page-header">
      <h1 class="page-title">报表管理</h1>
      <p class="page-subtitle">查看和管理日报表、周报表、月报表</p>
    </div>

    <el-tabs v-model="activeTab" type="card">
      <el-tab-pane label="日报表" name="daily">
        <div class="search-form">
          <el-row :gutter="16">
            <el-col :span="8">
              <el-date-picker
                v-model="dailySearch.startDate"
                type="date"
                placeholder="开始日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-col>
            <el-col :span="8">
              <el-date-picker
                v-model="dailySearch.endDate"
                type="date"
                placeholder="结束日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-col>
            <el-col :span="8">
              <el-button type="primary" @click="fetchDailyReports" :loading="loading">
                查询
              </el-button>
            </el-col>
          </el-row>
        </div>

        <div class="card-container">
          <el-table :data="dailyReports" border stripe v-loading="loading">
            <el-table-column prop="report_date" label="报表日期" width="140" />
            <el-table-column prop="city_count" label="监控城市数" width="120" />
            <el-table-column prop="avg_temperature" label="平均气温(℃)" width="120" />
            <el-table-column prop="max_temperature" label="最高气温(℃)" width="120" />
            <el-table-column prop="min_temperature" label="最低气温(℃)" width="120" />
            <el-table-column prop="avg_humidity" label="平均湿度(%)" width="120" />
            <el-table-column prop="total_precipitation" label="总降水量(mm)" width="120" />
            <el-table-column prop="created_at" label="生成时间" width="180">
              <template #default="{ row }">
                {{ formatTime(row.created_at) }}
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>

      <el-tab-pane label="周报表" name="weekly">
        <div class="search-form">
          <el-row :gutter="16">
            <el-col :span="8">
              <el-input-number
                v-model="weeklySearch.year"
                :min="2000"
                :max="2050"
                placeholder="选择年份"
                style="width: 100%"
              />
            </el-col>
            <el-col :span="8">
              <el-button type="primary" @click="fetchWeeklyReports" :loading="loading">
                查询
              </el-button>
            </el-col>
          </el-row>
        </div>

        <div class="card-container">
          <el-table :data="weeklyReports" border stripe v-loading="loading">
            <el-table-column prop="year" label="年份" width="100" />
            <el-table-column prop="week_number" label="周数" width="100" />
            <el-table-column label="时间范围" width="240">
              <template #default="{ row }">
                {{ row.start_date }} 至 {{ row.end_date }}
              </template>
            </el-table-column>
            <el-table-column prop="city_count" label="监控城市数" width="120" />
            <el-table-column prop="avg_temperature" label="平均气温(℃)" width="120" />
            <el-table-column prop="max_temperature" label="最高气温(℃)" width="120" />
            <el-table-column prop="min_temperature" label="最低气温(℃)" width="120" />
            <el-table-column prop="avg_humidity" label="平均湿度(%)" width="120" />
            <el-table-column prop="total_precipitation" label="总降水量(mm)" width="120" />
          </el-table>
        </div>
      </el-tab-pane>

      <el-tab-pane label="月报表" name="monthly">
        <div class="search-form">
          <el-row :gutter="16">
            <el-col :span="8">
              <el-input-number
                v-model="monthlySearch.year"
                :min="2000"
                :max="2050"
                placeholder="选择年份"
                style="width: 100%"
              />
            </el-col>
            <el-col :span="8">
              <el-button type="primary" @click="fetchMonthlyReports" :loading="loading">
                查询
              </el-button>
            </el-col>
          </el-row>
        </div>

        <div class="card-container">
          <el-table :data="monthlyReports" border stripe v-loading="loading">
            <el-table-column prop="year" label="年份" width="100" />
            <el-table-column prop="month" label="月份" width="100">
              <template #default="{ row }">
                {{ row.month }}月
              </template>
            </el-table-column>
            <el-table-column prop="city_count" label="监控城市数" width="120" />
            <el-table-column prop="avg_temperature" label="平均气温(℃)" width="120" />
            <el-table-column prop="max_temperature" label="最高气温(℃)" width="120" />
            <el-table-column prop="min_temperature" label="最低气温(℃)" width="120" />
            <el-table-column prop="avg_humidity" label="平均湿度(%)" width="120" />
            <el-table-column prop="total_precipitation" label="总降水量(mm)" width="120" />
          </el-table>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { reportApi } from '@/api/modules'
import dayjs from 'dayjs'

const loading = ref(false)
const activeTab = ref('daily')
const dailyReports = ref([])
const weeklyReports = ref([])
const monthlyReports = ref([])

const dailySearch = reactive({
  startDate: null,
  endDate: null
})

const weeklySearch = reactive({
  year: dayjs().year()
})

const monthlySearch = reactive({
  year: dayjs().year()
})

const fetchDailyReports = async () => {
  loading.value = true
  try {
    const params = {}
    if (dailySearch.startDate) params.start_date = dailySearch.startDate
    if (dailySearch.endDate) params.end_date = dailySearch.endDate

    const res = await reportApi.getDailyReports(params)
    dailyReports.value = res.data
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const fetchWeeklyReports = async () => {
  loading.value = true
  try {
    const res = await reportApi.getWeeklyReports({ year: weeklySearch.year })
    weeklyReports.value = res.data
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const fetchMonthlyReports = async () => {
  loading.value = true
  try {
    const res = await reportApi.getMonthlyReports({ year: monthlySearch.year })
    monthlyReports.value = res.data
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const formatTime = (time) => {
  return dayjs(time).format('YYYY-MM-DD HH:mm:ss')
}

onMounted(() => {
  fetchDailyReports()
})
</script>

<style lang="scss" scoped>
.reports-page {
  height: 100%;
}
</style>
