<template>
  <div class="city-manage-page">
    <div class="page-header flex-between">
      <div>
        <h1 class="page-title">城市管理</h1>
        <p class="page-subtitle">管理监控城市列表</p>
      </div>
      <el-button type="primary" @click="handleAddCity">
        <el-icon><Plus /></el-icon> 添加城市
      </el-button>
    </div>

    <div class="search-form">
      <el-row :gutter="16">
        <el-col :span="8">
          <el-input
            v-model="searchForm.keyword"
            placeholder="搜索城市名称或省份..."
            prefix-icon="Search"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-col>
        <el-col :span="8">
          <el-select
            v-model="searchForm.isHot"
            placeholder="是否热门"
            clearable
            style="width: 100%"
            @change="handleSearch"
          >
            <el-option label="热门城市" :value="true" />
            <el-option label="普通城市" :value="false" />
          </el-select>
        </el-col>
        <el-col :span="8">
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon> 查询
          </el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-col>
      </el-row>
    </div>

    <div class="card-container">
      <el-table
        :data="cityList"
        border
        stripe
        v-loading="loading"
        style="width: 100%"
      >
        <el-table-column prop="city_name" label="城市名称" min-width="120" />
        <el-table-column prop="city_code" label="城市代码" width="120" />
        <el-table-column prop="province" label="省份" width="100" />
        <el-table-column prop="country" label="国家" width="80" />
        <el-table-column prop="longitude" label="经度" width="120">
          <template #default="{ row }">
            {{ row.longitude?.toFixed(4) || '--' }}
          </template>
        </el-table-column>
        <el-table-column prop="latitude" label="纬度" width="120">
          <template #default="{ row }">
            {{ row.latitude?.toFixed(4) || '--' }}
          </template>
        </el-table-column>
        <el-table-column prop="is_hot" label="是否热门" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_hot ? 'danger' : 'info'" size="small">
              {{ row.is_hot ? '热门' : '普通' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEditCity(row)">
              编辑
            </el-button>
            <el-button type="danger" link @click="handleDeleteCity(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchCities"
          @current-change="fetchCities"
        />
      </div>
    </div>

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑城市' : '添加城市'"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="cityFormRef"
        :model="cityForm"
        :rules="cityRules"
        label-width="100px"
      >
        <el-form-item label="城市名称" prop="city_name">
          <el-input v-model="cityForm.city_name" placeholder="请输入城市名称" />
        </el-form-item>
        <el-form-item label="城市代码" prop="city_code">
          <el-input v-model="cityForm.city_code" placeholder="请输入城市代码" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="省份" prop="province">
          <el-input v-model="cityForm.province" placeholder="请输入省份" />
        </el-form-item>
        <el-form-item label="经度" prop="longitude">
          <el-input-number
            v-model="cityForm.longitude"
            :precision="6"
            :min="-180"
            :max="180"
            style="width: 100%"
            placeholder="请输入经度"
          />
        </el-form-item>
        <el-form-item label="纬度" prop="latitude">
          <el-input-number
            v-model="cityForm.latitude"
            :precision="6"
            :min="-90"
            :max="90"
            style="width: 100%"
            placeholder="请输入纬度"
          />
        </el-form-item>
        <el-form-item label="是否热门">
          <el-switch v-model="cityForm.is_hot" active-text="是" inactive-text="否" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { cityApi } from '@/api/modules'
import dayjs from 'dayjs'

const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const cityFormRef = ref(null)
const cityList = ref([])

const searchForm = reactive({
  keyword: '',
  isHot: null
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const cityForm = reactive({
  id: null,
  city_name: '',
  city_code: '',
  province: '',
  longitude: null,
  latitude: null,
  is_hot: false
})

const cityRules = {
  city_name: [{ required: true, message: '请输入城市名称', trigger: 'blur' }],
  city_code: [{ required: true, message: '请输入城市代码', trigger: 'blur' }],
  longitude: [{ required: true, message: '请输入经度', trigger: 'blur' }],
  latitude: [{ required: true, message: '请输入纬度', trigger: 'blur' }]
}

const fetchCities = async () => {
  loading.value = true
  try {
    const params = {
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize
    }
    if (searchForm.isHot !== null) {
      params.is_hot = searchForm.isHot
    }

    const res = await cityApi.getCities(params)
    cityList.value = res.data
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchCities()
}

const handleReset = () => {
  searchForm.keyword = ''
  searchForm.isHot = null
  handleSearch()
}

const handleAddCity = () => {
  isEdit.value = false
  Object.assign(cityForm, {
    id: null,
    city_name: '',
    city_code: '',
    province: '',
    longitude: null,
    latitude: null,
    is_hot: false
  })
  dialogVisible.value = true
}

const handleEditCity = (row) => {
  isEdit.value = true
  Object.assign(cityForm, {
    id: row.id,
    city_name: row.city_name,
    city_code: row.city_code,
    province: row.province || '',
    longitude: row.longitude,
    latitude: row.latitude,
    is_hot: row.is_hot
  })
  dialogVisible.value = true
}

const handleDeleteCity = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除城市 "${row.city_name}" 吗？`,
      '提示',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )

    await cityApi.deleteCity(row.id)
    ElMessage.success('删除成功')
    fetchCities()
  } catch (error) {
    if (error !== 'cancel') {
      console.error(error)
    }
  }
}

const handleSubmit = async () => {
  await cityFormRef.value?.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        if (isEdit.value) {
          await cityApi.updateCity(cityForm.id, {
            city_name: cityForm.city_name,
            province: cityForm.province,
            longitude: cityForm.longitude,
            latitude: cityForm.latitude,
            is_hot: cityForm.is_hot
          })
          ElMessage.success('更新成功')
        } else {
          await cityApi.createCity({
            city_name: cityForm.city_name,
            city_code: cityForm.city_code,
            province: cityForm.province,
            longitude: cityForm.longitude,
            latitude: cityForm.latitude,
            is_hot: cityForm.is_hot
          })
          ElMessage.success('添加成功')
        }
        dialogVisible.value = false
        fetchCities()
      } catch (error) {
        console.error(error)
      } finally {
        submitting.value = false
      }
    }
  })
}

const formatTime = (time) => {
  return dayjs(time).format('YYYY-MM-DD HH:mm:ss')
}

onMounted(() => {
  fetchCities()
})
</script>

<style lang="scss" scoped>
.city-manage-page {
  height: 100%;
}
</style>
