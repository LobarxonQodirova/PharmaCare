import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import inventoryApi from '../../api/inventoryApi';

export const fetchStock = createAsyncThunk(
  'inventory/fetchStock',
  async (params = {}, { rejectWithValue }) => {
    try {
      const { data } = await inventoryApi.listStock(params);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch stock');
    }
  }
);

export const fetchBatches = createAsyncThunk(
  'inventory/fetchBatches',
  async (params = {}, { rejectWithValue }) => {
    try {
      const { data } = await inventoryApi.listBatches(params);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch batches');
    }
  }
);

export const fetchExpiryAlerts = createAsyncThunk(
  'inventory/fetchExpiryAlerts',
  async (params = {}, { rejectWithValue }) => {
    try {
      const { data } = await inventoryApi.listExpiryAlerts(params);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch alerts');
    }
  }
);

export const fetchAlertSummary = createAsyncThunk(
  'inventory/fetchAlertSummary',
  async (_, { rejectWithValue }) => {
    try {
      const { data } = await inventoryApi.getAlertSummary();
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch summary');
    }
  }
);

export const fetchLowStock = createAsyncThunk(
  'inventory/fetchLowStock',
  async (_, { rejectWithValue }) => {
    try {
      const { data } = await inventoryApi.getLowStockMedicines();
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch low stock');
    }
  }
);

export const createBatch = createAsyncThunk(
  'inventory/createBatch',
  async (batchData, { rejectWithValue }) => {
    try {
      const { data } = await inventoryApi.createBatch(batchData);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data || 'Failed to create batch');
    }
  }
);

export const adjustStock = createAsyncThunk(
  'inventory/adjustStock',
  async (adjustmentData, { rejectWithValue }) => {
    try {
      const { data } = await inventoryApi.adjustStock(adjustmentData);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Stock adjustment failed');
    }
  }
);

export const acknowledgeAlert = createAsyncThunk(
  'inventory/acknowledgeAlert',
  async ({ id, notes }, { rejectWithValue }) => {
    try {
      const { data } = await inventoryApi.acknowledgeAlert(id, notes);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Acknowledge failed');
    }
  }
);

const initialState = {
  stock: [],
  batches: [],
  expiryAlerts: [],
  alertSummary: null,
  lowStockItems: [],
  pagination: { count: 0, totalPages: 0, currentPage: 1 },
  loading: false,
  error: null,
};

const inventorySlice = createSlice({
  name: 'inventory',
  initialState,
  reducers: {
    clearError(state) {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // Stock
      .addCase(fetchStock.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchStock.fulfilled, (state, action) => {
        state.loading = false;
        state.stock = action.payload.results || action.payload;
      })
      .addCase(fetchStock.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      // Batches
      .addCase(fetchBatches.fulfilled, (state, action) => {
        state.batches = action.payload.results || action.payload;
      })
      // Expiry Alerts
      .addCase(fetchExpiryAlerts.fulfilled, (state, action) => {
        state.expiryAlerts = action.payload.results || action.payload;
      })
      // Alert Summary
      .addCase(fetchAlertSummary.fulfilled, (state, action) => {
        state.alertSummary = action.payload;
      })
      // Low Stock
      .addCase(fetchLowStock.fulfilled, (state, action) => {
        state.lowStockItems = action.payload;
      })
      // Create Batch
      .addCase(createBatch.fulfilled, (state, action) => {
        state.batches.unshift(action.payload);
      })
      // Adjust Stock
      .addCase(adjustStock.fulfilled, (state) => {
        state.error = null;
      })
      // Acknowledge Alert
      .addCase(acknowledgeAlert.fulfilled, (state, action) => {
        const idx = state.expiryAlerts.findIndex(
          (a) => a.id === action.payload.id
        );
        if (idx !== -1) state.expiryAlerts[idx] = action.payload;
      });
  },
});

export const { clearError } = inventorySlice.actions;
export default inventorySlice.reducer;
