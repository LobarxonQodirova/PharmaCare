import api from './axiosConfig';

const BASE = '/medicines';

export const medicineApi = {
  // Medicines
  listMedicines: (params = {}) => api.get(`${BASE}/medicines/`, { params }),
  getMedicine: (id) => api.get(`${BASE}/medicines/${id}/`),
  createMedicine: (data) => api.post(`${BASE}/medicines/`, data),
  updateMedicine: (id, data) => api.put(`${BASE}/medicines/${id}/`, data),
  deleteMedicine: (id) => api.delete(`${BASE}/medicines/${id}/`),
  searchMedicines: (query) =>
    api.get(`${BASE}/medicines/search/`, { params: { q: query } }),

  // Interactions
  getMedicineInteractions: (id) =>
    api.get(`${BASE}/medicines/${id}/interactions/`),
  checkInteractions: (medicineIds) =>
    api.post(`${BASE}/medicines/check-interactions/`, {
      medicine_ids: medicineIds,
    }),

  // Categories
  listCategories: (params = {}) =>
    api.get(`${BASE}/categories/`, { params }),
  createCategory: (data) => api.post(`${BASE}/categories/`, data),
  updateCategory: (id, data) =>
    api.put(`${BASE}/categories/${id}/`, data),
  deleteCategory: (id) => api.delete(`${BASE}/categories/${id}/`),

  // Manufacturers
  listManufacturers: (params = {}) =>
    api.get(`${BASE}/manufacturers/`, { params }),
  createManufacturer: (data) =>
    api.post(`${BASE}/manufacturers/`, data),

  // Dosages
  listDosages: (medicineId) =>
    api.get(`${BASE}/dosages/`, { params: { medicine: medicineId } }),
  createDosage: (data) => api.post(`${BASE}/dosages/`, data),
  updateDosage: (id, data) => api.put(`${BASE}/dosages/${id}/`, data),

  // Drug Interactions
  listInteractions: (params = {}) =>
    api.get(`${BASE}/interactions/`, { params }),
  createInteraction: (data) =>
    api.post(`${BASE}/interactions/`, data),
};

export default medicineApi;
