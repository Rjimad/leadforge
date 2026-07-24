import axios from 'axios'

export const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response
  },
  async (error) => {
    const originalRequest = error.config

    // If 401 and not already retrying
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      try {
        const refreshToken = localStorage.getItem('refresh_token')
        if (refreshToken) {
          const response = await axios.post('/api/v1/auth/refresh', {
            refresh_token: refreshToken,
          })

          const { access_token } = response.data
          localStorage.setItem('access_token', access_token)
          api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`

          originalRequest.headers['Authorization'] = `Bearer ${access_token}`
          return api(originalRequest)
        }
      } catch (refreshError) {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        delete api.defaults.headers.common['Authorization']
        window.location.href = '/login'
      }
    }

    return Promise.reject(error)
  }
)

// Auth APIs
export const authApi = {
  login: (data: { email: string; password: string }) =>
    api.post('/auth/login', data),
  refresh: (data: { refresh_token: string }) =>
    api.post('/auth/refresh', data),
  logout: () => api.post('/auth/logout'),
  getMe: () => api.get('/auth/me'),
  updateProfile: (data: Record<string, unknown>) =>
    api.put('/auth/me', data),
  getApiKeys: () => api.get('/auth/api-keys'),
  createApiKey: (data: { name: string }) => api.post('/auth/api-keys', data),
  deleteApiKey: (keyId: string) => api.delete(`/auth/api-keys/${keyId}`),
}

// Discovery APIs
export const discoveryApi = {
  discover: (data: {
    provider: string
    query?: string
    limit?: number
    apply_filters?: boolean
    apply_deduplication?: boolean
    score_leads?: boolean
  }) => api.post('/discover', data),
  getJobs: () => api.get('/discover/jobs'),
  getResults: (jobId?: string) => api.get('/discover/results', { params: { job_id: jobId } }),
  getJob: (jobId: string) => api.get(`/discover/${jobId}`),
  cancelJob: (jobId: string) => api.post(`/discover/${jobId}/cancel`),
  getLeads: (params?: {
    limit?: number
    cursor?: string
    status?: string
    min_score?: number
    max_score?: number
    shopify_detected?: boolean
    created_after?: string
    created_before?: string
    sort?: string
  }) => api.get('/leads', { params }),
  getLead: (id: string) => api.get(`/leads/${id}`),
}

// Store APIs
export const storesApi = {
  getAll: (params?: {
    limit?: number
    cursor?: string
    status?: string
    min_score?: number
    max_score?: number
    platform?: string
    shopify_detected?: boolean
    created_after?: string
    created_before?: string
    sort?: string
  }) => api.get('/stores', { params }),
  getById: (id: string) => api.get(`/stores/${id}`),
  getStore: (id: string) => api.get(`/stores/${id}`),
  delete: (id: string) => api.delete(`/stores/${id}`),
}

// Audit APIs
export const auditApi = {
  start: (data: { store_url: string; formats?: string[]; skip_ai?: boolean }) =>
    api.post('/audit', data),
  getById: (id: string) => api.get(`/audit/${id}`),
  getAudit: (id: string) => api.get(`/audit/${id}`),
  getIssues: (id: string, params?: {
    limit?: number
    cursor?: string
    category?: string
    severity?: string
    min_opportunity_score?: number
    max_opportunity_score?: number
    analyzer?: string
    is_resolved?: boolean
    created_after?: string
    created_before?: string
    sort?: string
  }) => api.get(`/audit/${id}/issues`, { params }),
  getEvidence: (id: string) => api.get(`/audit/${id}/evidence`),
  getSummary: (id: string) => api.get(`/audit/${id}/summary`),
  getJobs: () => api.get('/audit/jobs'),
  getByStore: (storeId: string) => api.get(`/audit/${storeId}`),
}

// Qualification APIs
export const qualificationApi = {
  qualify: (data: { store_id: string }) => api.post('/qualify', data),
  getByStoreId: (storeId: string) => api.get(`/qualify/${storeId}`),
  getQualification: (storeId: string) => api.get(`/qualify/${storeId}`),
}

// Report APIs
export const reportsApi = {
  generate: (data: { store_id: string; formats?: string[] }) =>
    api.post('/reports', data),
  getById: (id: string) => api.get(`/reports/${id}`),
  download: (id: string) => api.get(`/reports/${id}/download`),
  getJobs: () => api.get('/report/jobs'),
  getByStore: (storeId: string) => api.get(`/reports/store/${storeId}`),
}

// Outreach APIs
export const outreachApi = {
  generate: (data: { lead_id: string; type?: string; recipient_name?: string }) =>
    api.post('/outreach', data),
  getByLeadId: (leadId: string) => api.get(`/outreach/${leadId}`),
  getOutreach: (leadId: string) => api.get(`/outreach/${leadId}`),
  update: (leadId: string, data: { subject?: string; body?: string; status?: string }) =>
    api.put(`/outreach/${leadId}`, data),
}

// Campaign APIs
export const campaignsApi = {
  getLeads: (params?: {
    limit?: number
    cursor?: string
    status?: string
    min_priority_score?: number
    max_priority_score?: number
    shopify_detected?: boolean
    audited?: boolean
    contacted?: boolean
    country?: string
    niche?: string
    created_after?: string
    created_before?: string
    sort?: string
  }) => api.get('/campaigns/leads', { params }),
  getLeadById: (id: string) => api.get(`/campaigns/leads/${id}`),
  getCampaigns: () => api.get('/campaigns'),
  getWorkflows: () => api.get('/campaigns/workflows'),
  createCampaign: (data: { name: string }) => api.post('/campaigns', data),
}

// Automation APIs
export const automationApi = {
  runPipeline: (data: { lead_ids: string[]; workflow_name?: string; resume?: boolean }) =>
    api.post('/pipeline/run', data),
  pausePipeline: () => api.post('/pipeline/pause'),
  resumePipeline: () => api.post('/pipeline/resume'),
  getStatus: () => api.get('/pipeline/status'),
}

// Billing APIs
export const billingApi = {
  getSubscription: () => api.get('/billing/subscription'),
}

// Logs APIs
export const logsApi = {
  getLogs: (params?: { limit?: number; cursor?: string; level?: string; search?: string }) =>
    api.get('/logs', { params }),
}

// Notifications APIs
export const notificationsApi = {
  getNotifications: () => api.get('/notifications'),
  markNotificationAsRead: (id: string) => api.put(`/notifications/${id}/read`),
  markAllNotificationsAsRead: () => api.put('/notifications/read-all'),
}

// Organizations APIs
export const organizationsApi = {
  getOrganizations: () => api.get('/organizations'),
  createOrganization: (data: { name: string }) => api.post('/organizations', data),
}

// Team Members APIs
export const teamMembersApi = {
  getTeamMembers: () => api.get('/team/members'),
  inviteMember: (data: { email: string; role: string }) =>
    api.post('/team/members', data),
}

// Metrics APIs
export const metricsApi = {
  getMetrics: () => api.get('/metrics'),
}

// Health APIs
export const healthApi = {
  check: () => api.get('/health'),
  ready: () => api.get('/ready'),
}
