import api from './axiosConfig';

const BASE = '/sales';

export const salesApi = {
  // Sales
  listSales: (params = {}) => api.get(`${BASE}/sales/`, { params }),
  getSale: (id) => api.get(`${BASE}/sales/${id}/`),
  createSale: (data) => api.post(`${BASE}/sales/`, data),
  completeSale: (id, paymentData) =>
    api.post(`${BASE}/sales/${id}/complete/`, paymentData),
  voidSale: (id) => api.post(`${BASE}/sales/${id}/void/`),
  getTodaySummary: () => api.get(`${BASE}/sales/today/`),

  // Sale Items
  listSaleItems: (saleId) =>
    api.get(`${BASE}/sale-items/`, { params: { sale: saleId } }),
  addSaleItem: (data) => api.post(`${BASE}/sale-items/`, data),
  updateSaleItem: (id, data) =>
    api.put(`${BASE}/sale-items/${id}/`, data),
  removeSaleItem: (id) => api.delete(`${BASE}/sale-items/${id}/`),

  // Receipts
  listReceipts: (params = {}) =>
    api.get(`${BASE}/receipts/`, { params }),
  getReceipt: (id) => api.get(`${BASE}/receipts/${id}/`),
  getReceiptBySale: (saleId) =>
    api.get(`${BASE}/receipts/`, { params: { sale: saleId } }),

  // Returns
  listReturns: (params = {}) =>
    api.get(`${BASE}/returns/`, { params }),
  createReturn: (data) => api.post(`${BASE}/returns/`, data),
  approveReturn: (id) =>
    api.post(`${BASE}/returns/${id}/approve/`),
};

export default salesApi;
