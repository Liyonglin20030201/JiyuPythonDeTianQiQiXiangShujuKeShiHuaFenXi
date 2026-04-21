import api from './index'
import qs from 'qs'

export const authApi = {
  login(data) {
    return api.post('/auth/login', qs.stringify(data), {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      }
    })
  },

  register(data) {
    return api.post('/auth/register', data)
  },

  getCurrentUser() {
    return api.get('/auth/me')
  },

  getAllUsers() {
    return api.get('/auth/users')
  },

  updateUserRole(userId, role) {
    return api.put(`/auth/users/${userId}/role?role=${role}`)
  },

  updateUserStatus(userId, isActive) {
    return api.put(`/auth/users/${userId}/status?is_active=${isActive}`)
  },

  deleteUser(userId) {
    return api.delete(`/auth/users/${userId}`)
  }
}

export const cityApi = {
  getCities(params = {}) {
    return api.get('/cities/', { params })
  },

  searchCities(keyword) {
    return api.get(`/cities/search?keyword=${encodeURIComponent(keyword)}`)
  },

  getCity(cityId) {
    return api.get(`/cities/${cityId}`)
  },

  createCity(data) {
    return api.post('/cities/', data)
  },

  updateCity(cityId, data) {
    return api.put(`/cities/${cityId}`, data)
  },

  deleteCity(cityId) {
    return api.delete(`/cities/${cityId}`)
  },

  batchCreateCities(cities) {
    return api.post('/cities/batch', cities)
  }
}

export const weatherApi = {
  getAllRealtime(params = {}) {
    return api.get('/weather/realtime', { params })
  },

  getRealtimeByCity(cityId) {
    return api.get(`/weather/realtime/${cityId}`)
  },

  getWeatherMap() {
    return api.get('/weather/map')
  },

  getHotCitiesWeather() {
    return api.get('/weather/hot')
  },

  getWeatherStats() {
    return api.get('/weather/stats')
  }
}

export const historyApi = {
  getHistory(cityId, params = {}) {
    return api.get(`/history/${cityId}`, { params })
  },

  getStatistics(cityId, params = {}) {
    return api.get(`/history/${cityId}/statistics`, { params })
  },

  getDailyTrend(cityId, startDate, endDate) {
    return api.get(`/history/${cityId}/trend/daily`, {
      params: { start_date: startDate, end_date: endDate }
    })
  },

  getMonthlyTrend(cityId, year) {
    return api.get(`/history/${cityId}/trend/monthly`, { params: { year } })
  },

  getYearlyTrend(cityId, startYear, endYear) {
    return api.get(`/history/${cityId}/trend/yearly`, {
      params: { start_year: startYear, end_year: endYear }
    })
  },

  exportData(cityId, params = {}) {
    return api.get(`/history/export/${cityId}`, {
      params,
      responseType: 'blob'
    })
  },

  getAnomalies(cityId, params = {}) {
    return api.get(`/history/anomalies/${cityId}`, { params })
  }
}

export const analysisApi = {
  compareCities(cityIds, params = {}) {
    return api.post('/analysis/compare', cityIds, { params })
  },

  getCorrelation(cityId, params) {
    return api.get('/analysis/correlation', { params: { city_id: cityId, ...params } })
  },

  getWindAnalysis(cityId, params = {}) {
    return api.get(`/analysis/wind/${cityId}`, { params })
  }
}

export const reportApi = {
  getDailyReports(params = {}) {
    return api.get('/reports/daily', { params })
  },

  getDailyReport(date) {
    return api.get(`/reports/daily/${date}`)
  },

  getWeeklyReports(params = {}) {
    return api.get('/reports/weekly', { params })
  },

  getWeeklyReport(year, weekNumber) {
    return api.get(`/reports/weekly/${year}/${weekNumber}`)
  },

  getMonthlyReports(params = {}) {
    return api.get('/reports/monthly', { params })
  },

  getMonthlyReport(year, month) {
    return api.get(`/reports/monthly/${year}/${month}`)
  }
}

export const adminApi = {
  refreshRealtime() {
    return api.post('/admin/refresh/realtime')
  },

  generateDailyReport() {
    return api.post('/admin/generate/daily-report')
  },

  generateWeeklyReport() {
    return api.post('/admin/generate/weekly-report')
  },

  generateMonthlyReport() {
    return api.post('/admin/generate/monthly-report')
  },

  clearCache() {
    return api.post('/admin/cache/clear')
  },

  getLogs(params = {}) {
    return api.get('/admin/logs', { params })
  },

  getSystemInfo() {
    return api.get('/admin/system/info')
  }
}
