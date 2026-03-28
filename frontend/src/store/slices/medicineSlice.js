import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import medicineApi from '../../api/medicineApi';

export const fetchMedicines = createAsyncThunk(
  'medicines/fetchMedicines',
  async (params = {}, { rejectWithValue }) => {
    try {
      const { data } = await medicineApi.listMedicines(params);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch medicines');
    }
  }
);

export const fetchMedicine = createAsyncThunk(
  'medicines/fetchMedicine',
  async (id, { rejectWithValue }) => {
    try {
      const { data } = await medicineApi.getMedicine(id);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch medicine');
    }
  }
);

export const createMedicine = createAsyncThunk(
  'medicines/createMedicine',
  async (medicineData, { rejectWithValue }) => {
    try {
      const { data } = await medicineApi.createMedicine(medicineData);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data || 'Failed to create medicine');
    }
  }
);

export const updateMedicine = createAsyncThunk(
  'medicines/updateMedicine',
  async ({ id, data: medicineData }, { rejectWithValue }) => {
    try {
      const { data } = await medicineApi.updateMedicine(id, medicineData);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data || 'Failed to update medicine');
    }
  }
);

export const deleteMedicine = createAsyncThunk(
  'medicines/deleteMedicine',
  async (id, { rejectWithValue }) => {
    try {
      await medicineApi.deleteMedicine(id);
      return id;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to delete medicine');
    }
  }
);

export const searchMedicines = createAsyncThunk(
  'medicines/searchMedicines',
  async (query, { rejectWithValue }) => {
    try {
      const { data } = await medicineApi.searchMedicines(query);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Search failed');
    }
  }
);

export const checkInteractions = createAsyncThunk(
  'medicines/checkInteractions',
  async (medicineIds, { rejectWithValue }) => {
    try {
      const { data } = await medicineApi.checkInteractions(medicineIds);
      return data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Interaction check failed');
    }
  }
);

const initialState = {
  list: [],
  currentMedicine: null,
  searchResults: [],
  interactionResults: null,
  pagination: { count: 0, totalPages: 0, currentPage: 1 },
  loading: false,
  error: null,
};

const medicineSlice = createSlice({
  name: 'medicines',
  initialState,
  reducers: {
    clearCurrentMedicine(state) {
      state.currentMedicine = null;
    },
    clearSearchResults(state) {
      state.searchResults = [];
    },
    clearInteractionResults(state) {
      state.interactionResults = null;
    },
    clearError(state) {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch list
      .addCase(fetchMedicines.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchMedicines.fulfilled, (state, action) => {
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
      .addCase(fetchMedicines.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      // Fetch single
      .addCase(fetchMedicine.pending, (state) => {
        state.loading = true;
      })
      .addCase(fetchMedicine.fulfilled, (state, action) => {
        state.loading = false;
        state.currentMedicine = action.payload;
      })
      .addCase(fetchMedicine.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      // Create
      .addCase(createMedicine.fulfilled, (state, action) => {
        state.list.unshift(action.payload);
      })
      // Update
      .addCase(updateMedicine.fulfilled, (state, action) => {
        const idx = state.list.findIndex((m) => m.id === action.payload.id);
        if (idx !== -1) state.list[idx] = action.payload;
        if (state.currentMedicine?.id === action.payload.id) {
          state.currentMedicine = action.payload;
        }
      })
      // Delete
      .addCase(deleteMedicine.fulfilled, (state, action) => {
        state.list = state.list.filter((m) => m.id !== action.payload);
      })
      // Search
      .addCase(searchMedicines.fulfilled, (state, action) => {
        state.searchResults = action.payload;
      })
      // Interactions
      .addCase(checkInteractions.fulfilled, (state, action) => {
        state.interactionResults = action.payload;
      });
  },
});

export const {
  clearCurrentMedicine,
  clearSearchResults,
  clearInteractionResults,
  clearError,
} = medicineSlice.actions;

export default medicineSlice.reducer;
