<template>
  <div class="user-manage-page">
    <div class="page-header">
      <h1 class="page-title">用户管理</h1>
      <p class="page-subtitle">管理系统用户和权限</p>
    </div>

    <div class="card-container">
      <el-table
        :data="userList"
        border
        stripe
        v-loading="loading"
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" min-width="120" />
        <el-table-column prop="email" label="邮箱" min-width="180" />
        <el-table-column prop="role" label="角色" width="100">
          <template #default="{ row }">
            <el-tag :type="row.role === 'admin' ? 'danger' : 'primary'" size="small">
              {{ row.role === 'admin' ? '管理员' : '普通用户' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
              {{ row.is_active ? '正常' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-dropdown @command="(command) => handleAction(command, row)">
              <span class="el-dropdown-link">
                操作 <el-icon class="el-icon--right"><ArrowDown /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item
                    command="promote"
                    v-if="row.role !== 'admin'"
                  >
                    <el-icon><Promotion /></el-icon> 设为管理员
                  </el-dropdown-item>
                  <el-dropdown-item
                    command="demote"
                    v-if="row.role === 'admin' && row.id !== currentUserId"
                  >
                    <el-icon><Rank /></el-icon> 取消管理员
                  </el-dropdown-item>
                  <el-dropdown-item
                    :command="row.is_active ? 'disable' : 'enable'"
                    :divided="true"
                  >
                    <el-icon v-if="row.is_active"><Close /></el-icon>
                    <el-icon v-else><Check /></el-icon>
                    {{ row.is_active ? '禁用用户' : '启用用户' }}
                  </el-dropdown-item>
                  <el-dropdown-item
                    command="delete"
                    :divided="true"
                    v-if="row.id !== currentUserId"
                  >
                    <el-icon><Delete /></el-icon> 删除用户
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { authApi } from '@/api/modules'
import { useUserStore } from '@/stores/user'
import dayjs from 'dayjs'

const userStore = useUserStore()
const loading = ref(false)
const userList = ref([])

const currentUserId = computed(() => userStore.userInfo?.id)

const fetchUsers = async () => {
  loading.value = true
  try {
    const res = await authApi.getAllUsers()
    userList.value = res.data
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const handleAction = async (command, row) => {
  try {
    let confirmMsg = ''

    switch (command) {
      case 'promote':
        confirmMsg = `确定要将用户 "${row.username}" 设为管理员吗？`
        break
      case 'demote':
        confirmMsg = `确定要取消用户 "${row.username}" 的管理员权限吗？`
        break
      case 'disable':
        confirmMsg = `确定要禁用用户 "${row.username}" 吗？`
        break
      case 'enable':
        confirmMsg = `确定要启用用户 "${row.username}" 吗？`
        break
      case 'delete':
        confirmMsg = `确定要删除用户 "${row.username}" 吗？此操作不可恢复！`
        break
    }

    if (command !== 'delete') {
      await ElMessageBox.confirm(confirmMsg, '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: command === 'delete' ? 'error' : 'warning'
      })
    } else {
      await ElMessageBox.confirm(confirmMsg, '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'error'
      })
    }

    switch (command) {
      case 'promote':
        await authApi.updateUserRole(row.id, 'admin')
        ElMessage.success('已设为管理员')
        break
      case 'demote':
        await authApi.updateUserRole(row.id, 'user')
        ElMessage.success('已取消管理员权限')
        break
      case 'disable':
        await authApi.updateUserStatus(row.id, false)
        ElMessage.success('已禁用用户')
        break
      case 'enable':
        await authApi.updateUserStatus(row.id, true)
        ElMessage.success('已启用用户')
        break
      case 'delete':
        await authApi.deleteUser(row.id)
        ElMessage.success('已删除用户')
        break
    }

    fetchUsers()
  } catch (error) {
    if (error !== 'cancel') {
      console.error(error)
    }
  }
}

const formatTime = (time) => {
  return dayjs(time).format('YYYY-MM-DD HH:mm:ss')
}

onMounted(() => {
  fetchUsers()
})
</script>

<style lang="scss" scoped>
.user-manage-page {
  height: 100%;
}

.el-dropdown-link {
  cursor: pointer;
  color: #409eff;
  display: flex;
  align-items: center;

  &:hover {
    color: #66b1ff;
  }
}
</style>
