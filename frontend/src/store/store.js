import { configureStore } from '@reduxjs/toolkit';
import authReducer from './slices/authSlice';
import medicineReducer from './slices/medicineSlice';
import inventoryReducer from './slices/inventorySlice';
import salesReducer from './slices/salesSlice';

const store = configureStore({
  reducer: {
    auth: authReducer,
    medicines: medicineReducer,
    inventory: inventoryReducer,
    sales: salesReducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: ['auth/login/fulfilled'],
      },
    }),
  devTools: process.env.NODE_ENV !== 'production',
});

export default store;
