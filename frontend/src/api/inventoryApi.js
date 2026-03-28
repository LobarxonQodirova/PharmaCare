import api from './axiosConfig';

const BASE = '/inventory';

export const inventoryApi = {
  // Medicines (inventory context)
  listMedicines: (params = {}) => api.get(`${BASE}/medicines/`, { params }),
  getMedicine: (id) => api.get(`${BASE}/medicines/${id}/`),
  getMedicineStockInfo: (id) =>
    api.get(`${BASE}/medicines/${id}/stock_info/`),
  getLowStockMedicines: () => api.get(`${BASE}/medicines/low_stock/`),
  searchMedicines: (query) =>
    api.get(`${BASE}/medicines/search/`, { params: { q: query } }),

  // Categories
  listCategories: (params = {}) =>
    api.get(`${BASE}/categories/`, { params }),

  // Suppliers
  listSuppliers: (params = {}) =>
    api.get(`${BASE}/suppliers/`, { params }),
  getSupplier: (id) => api.get(`${BASE}/suppliers/${id}/`),
  createSupplier: (data) => api.post(`${BASE}/suppliers/`, data),
  updateSupplier: (id, data) =>
    api.put(`${BASE}/suppliers/${id}/`, data),

  // Batches
  listBatches: (params = {}) => api.get(`${BASE}/batches/`, { params }),
  getBatch: (id) => api.get(`${BASE}/batches/${id}/`),
  createBatch: (data) => api.post(`${BASE}/batches/`, data),
  getExpiringSoon: (days = 90) =>
    api.get(`${BASE}/batches/expiring_soon/`, { params: { days } }),

  // Stock
  listStock: (params = {}) => api.get(`${BASE}/stock/`, { params }),
  adjustStock: (data) => api.post(`${BASE}/stock/adjust/`, data),

  // Expiry Alerts
  listExpiryAlerts: (params = {}) =>
    api.get(`${BASE}/expiry-alerts/`, { params }),
  acknowledgeAlert: (id, notes = '') =>
    api.patch(`${BASE}/expiry-alerts/${id}/acknowledge/`, { notes }),
  getAlertSummary: () =>
    api.get(`${BASE}/expiry-alerts/summary/`),
};

export default inventoryApi;
