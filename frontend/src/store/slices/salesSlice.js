import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import salesApi from '../../api/salesApi';

export const fetchSales = createAsyncThunk(
  'sales/fetchSales',
  async (params = {}, { rejectWithValue }) => {
    try {
      const { data } = await salesApi.listSales(params);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch sales');
    }
  }
);

export const fetchSale = createAsyncThunk(
  'sales/fetchSale',
  async (id, { rejectWithValue }) => {
    try {
      const { data } = await salesApi.getSale(id);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch sale');
    }
  }
);

export const createSale = createAsyncThunk(
  'sales/createSale',
  async (saleData, { rejectWithValue }) => {
    try {
      const { data } = await salesApi.createSale(saleData);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data || 'Failed to create sale');
    }
  }
);

export const completeSale = createAsyncThunk(
  'sales/completeSale',
  async ({ id, paymentData }, { rejectWithValue }) => {
    try {
      const { data } = await salesApi.completeSale(id, paymentData);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to complete sale');
    }
  }
);

export const voidSale = createAsyncThunk(
  'sales/voidSale',
  async (id, { rejectWithValue }) => {
    try {
      const { data } = await salesApi.voidSale(id);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to void sale');
    }
  }
);

export const addSaleItem = createAsyncThunk(
  'sales/addSaleItem',
  async (itemData, { rejectWithValue }) => {
    try {
      const { data } = await salesApi.addSaleItem(itemData);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data || 'Failed to add item');
    }
  }
);

export const removeSaleItem = createAsyncThunk(
  'sales/removeSaleItem',
  async (id, { rejectWithValue }) => {
    try {
      await salesApi.removeSaleItem(id);
      return id;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to remove item');
    }
  }
);

export const fetchTodaySummary = createAsyncThunk(
  'sales/fetchTodaySummary',
  async (_, { rejectWithValue }) => {
    try {
      const { data } = await salesApi.getTodaySummary();
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch summary');
    }
  }
);

const initialState = {
  list: [],
  currentSale: null,
  currentReceipt: null,
  todaySummary: null,
  cart: [],
  pagination: { count: 0, totalPages: 0, currentPage: 1 },
  loading: false,
  error: null,
};

const salesSlice = createSlice({
  name: 'sales',
  initialState,
  reducers: {
    clearCurrentSale(state) {
      state.currentSale = null;
      state.currentReceipt = null;
    },
    clearCart(state) {
      state.cart = [];
    },
    addToCart(state, action) {
      const existing = state.cart.find(
        (item) => item.medicine_id === action.payload.medicine_id
      );
      if (existing) {
        existing.quantity += action.payload.quantity;
      } else {
        state.cart.push(action.payload);
      }
    },
    removeFromCart(state, action) {
      state.cart = state.cart.filter(
        (item) => item.medicine_id !== action.payload
      );
    },
    updateCartItemQuantity(state, action) {
      const item = state.cart.find(
        (i) => i.medicine_id === action.payload.medicine_id
      );
      if (item) {
        item.quantity = action.payload.quantity;
      }
    },
    clearError(state) {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch list
      .addCase(fetchSales.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchSales.fulfilled, (state, action) => {
        state.loading = false;
        state.list = action.payload.results || action.payload;
        if (action.payload.count !== undefined) {
          state.pagination = {
            count: action.payload.count,
            totalPages: action.payload.total_pages,
            currentPage: action.payload.current_page,
          };
        }
      })
      .addCase(fetchSales.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      // Fetch single
      .addCase(fetchSale.fulfilled, (state, action) => {
        state.currentSale = action.payload;
      })
      // Create
      .addCase(createSale.fulfilled, (state, action) => {
        state.currentSale = action.payload;
        state.list.unshift(action.payload);
      })
      // Complete
      .addCase(completeSale.fulfilled, (state, action) => {
        state.currentSale = action.payload.sale;
        state.currentReceipt = action.payload.receipt;
        const idx = state.list.findIndex(
          (s) => s.id === action.payload.sale.id
        );
        if (idx !== -1) state.list[idx] = action.payload.sale;
        state.cart = [];
      })
      // Void
      .addCase(voidSale.fulfilled, (state, action) => {
        const idx = state.list.findIndex((s) => s.id === action.payload.id);
        if (idx !== -1) state.list[idx] = action.payload;
      })
      // Add item
      .addCase(addSaleItem.fulfilled, (state, action) => {
        if (state.currentSale) {
          state.currentSale.items = [
            ...(state.currentSale.items || []),
            action.payload,
          ];
        }
      })
      // Remove item
      .addCase(removeSaleItem.fulfilled, (state, action) => {
        if (state.currentSale) {
          state.currentSale.items = state.currentSale.items.filter(
            (i) => i.id !== action.payload
          );
        }
      })
      // Today summary
      .addCase(fetchTodaySummary.fulfilled, (state, action) => {
        state.todaySummary = action.payload;
      });
  },
});

export const {
  clearCurrentSale,
  clearCart,
  addToCart,
  removeFromCart,
  updateCartItemQuantity,
  clearError,
} = salesSlice.actions;

export default salesSlice.reducer;
