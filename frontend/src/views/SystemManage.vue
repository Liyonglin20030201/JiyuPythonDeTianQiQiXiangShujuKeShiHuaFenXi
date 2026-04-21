<template>
  <div class="system-manage-page">
    <div class="page-header">
      <h1 class="page-title">系统管理</h1>
      <p class="page-subtitle">系统配置和数据管理</p>
    </div>

    <el-row :gutter="20">
      <el-col :span="12">
        <div class="card-container">
          <div class="chart-title">系统信息</div>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="Python版本">
              {{ systemInfo.python_version || '--' }}
            </el-descriptions-item>
            <el-descriptions-item label="操作系统">
              {{ systemInfo.platform || '--' }}
            </el-descriptions-item>
            <el-descriptions-item label="城市数量">
              {{ systemInfo.database?.cities_count || 0 }}
            </el-descriptions-item>
            <el-descriptions-item label="实时数据记录">
              {{ systemInfo.database?.realtime_records || 0 }}
            </el-descriptions-item>
            <el-descriptions-item label="历史数据记录">
              {{ systemInfo.database?.historical_records || 0 }}
            </el-descriptions-item>
            <el-descriptions-item label="用户数量">
              {{ systemInfo.database?.users_count || 0 }}
            </el-descriptions-item>
            <el-descriptions-item label="定时任务状态">
              <el-tag :type="systemInfo.scheduler?.running ? 'success' : 'danger'" size="small">
                {{ systemInfo.scheduler?.running ? '运行中' : '已停止' }}
              </el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </el-col>

      <el-col :span="12">
        <div class="card-container">
          <div class="chart-title">数据管理</div>
          <el-divider content-position="left">天气数据</el-divider>
          <el-button type="primary" @click="handleRefreshRealtime" :loading="refreshing">
            <el-icon><Refresh /></el-icon> 刷新实时天气
          </el-button>
          <el-divider content-position="left">报表生成</el-divider>
          <el-space>
            <el-button type="success" @click="handleGenerateDaily">
              <el-icon><Document /></el-icon> 生成日报表
            </el-button>
            <el-button type="success" @click="handleGenerateWeekly">
              <el-icon><Calendar /></el-icon> 生成周报表
            </el-button>
            <el-button type="success" @click="handleGenerateMonthly">
              <el-icon><TrendCharts /></el-icon> 生成月报表
            </el-button>
          </el-space>
          <el-divider content-position="left">缓存管理</el-divider>
          <el-button type="danger" @click="handleClearCache">
            <el-icon><Delete /></el-icon> 清除缓存
          </el-button>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt-20">
      <el-col :span="24">
        <div class="card-container">
          <div class="flex-between mb-16">
            <div class="chart-title">系统日志</div>
            <div>
              <el-select
                v-model="logFilter.level"
                placeholder="日志级别"
                clearable
                style="width: 120px; margin-right: 10px;"
              >
                <el-option label="INFO" value="INFO" />
                <el-option label="WARNING" value="WARNING" />
                <el-option label="ERROR" value="ERROR" />
              </el-select>
              <el-button type="primary" @click="fetchLogs" :loading="logsLoading">
                查询
              </el-button>
            </div>
          </div>
          <el-table
            :data="logsList"
            border
            stripe
            v-loading="logsLoading"
            style="width: 100%"
            max-height="400"
          >
            <el-table-column prop="log_level" label="级别" width="100">
              <template #default="{ row }">
                <el-tag
                  :type="getLogLevelType(row.log_level)"
                  size="small"
                >
                  {{ row.log_level }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="module" label="模块" width="120" />
            <el-table-column prop="message" label="消息" min-width="300" />
            <el-table-column prop="created_at" label="时间" width="180">
              <template #default="{ row }">
                {{ formatTime(row.created_at) }}
              </template>
            </el-table-column>
          </el-table>
          <div class="pagination-container">
            <el-pagination
              v-model:current-page="logPagination.page"
              v-model:page-size="logPagination.pageSize"
              :page-sizes="[10, 20, 50, 100]"
              :total="logPagination.total"
              layout="total, sizes, prev, pager, next"
              @size-change="fetchLogs"
              @current-change="fetchLogs"
            />
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/modules'
import dayjs from 'dayjs'

const refreshing = ref(false)
const logsLoading = ref(false)
const systemInfo = ref({})
const logsList = ref([])

const logFilter = reactive({
  level: null
})

const logPagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const fetchSystemInfo = async () => {
  try {
    const res = await adminApi.getSystemInfo()
    systemInfo.value = res.data
  } catch (error) {
    console.error(error)
  }
}

const fetchLogs = async () => {
  logsLoading.value = true
  try {
    const params = {
      page: logPagination.page,
      page_size: logPagination.pageSize
    }
    if (logFilter.level) {
      params.log_level = logFilter.level
    }

    const res = await adminApi.getLogs(params)
    logsList.value = res.data.items
    logPagination.total = res.data.total
  } catch (error) {
    console.error(error)
  } finally {
    logsLoading.value = false
  }
}

const handleRefreshRealtime = async () => {
  refreshing.value = true
  try {
    await adminApi.refreshRealtime()
    ElMessage.success('刷新任务已提交')
  } catch (error) {
    console.error(error)
  } finally {
    refreshing.value = false
  }
}

const handleGenerateDaily = async () => {
  try {
    await adminApi.generateDailyReport()
    ElMessage.success('日报表生成任务已提交')
  } catch (error) {
    console.error(error)
  }
}

const handleGenerateWeekly = async () => {
  try {
    await adminApi.generateWeeklyReport()
    ElMessage.success('周报表生成任务已提交')
  } catch (error) {
    console.error(error)
  }
}

const handleGenerateMonthly = async () => {
  try {
    await adminApi.generateMonthlyReport()
    ElMessage.success('月报表生成任务已提交')
  } catch (error) {
    console.error(error)
  }
}

const handleClearCache = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要清除所有缓存吗？',
      '提示',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )

    await adminApi.clearCache()
    ElMessage.success('缓存已清除')
  } catch (error) {
    if (error !== 'cancel') {
      console.error(error)
    }
  }
}

const getLogLevelType = (level) => {
  switch (level) {
    case 'INFO':
      return 'info'
    case 'WARNING':
      return 'warning'
    case 'ERROR':
      return 'danger'
    default:
      return 'info'
  }
}

const formatTime = (time) => {
  return dayjs(time).format('YYYY-MM-DD HH:mm:ss')
}

onMounted(() => {
  fetchSystemInfo()
  fetchLogs()
})
</script>

<style lang="scss" scoped>
.system-manage-page {
  height: 100%;
}
</style>
