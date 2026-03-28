import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchLowStock, fetchAlertSummary } from '../../store/slices/inventorySlice';

const StockAlert = () => {
  const dispatch = useDispatch();
  const { lowStockItems, alertSummary } = useSelector(
    (state) => state.inventory
  );

  useEffect(() => {
    dispatch(fetchLowStock());
    dispatch(fetchAlertSummary());
  }, [dispatch]);

  const lowStockCount = lowStockItems.length;
  const expiryCount = alertSummary?.unacknowledged_total || 0;

  if (lowStockCount === 0 && expiryCount === 0) return null;

  return (
    <div className="row g-3 mb-4">
      {lowStockCount > 0 && (
        <div className="col-md-6">
          <div className="alert alert-warning d-flex align-items-center mb-0">
            <i className="bi bi-exclamation-triangle-fill me-2 fs-5" />
            <div>
              <strong>{lowStockCount}</strong> medicine(s) are running low on
              stock and need reordering.
            </div>
          </div>
        </div>
      )}

      {expiryCount > 0 && (
        <div className="col-md-6">
          <div className="alert alert-danger d-flex align-items-center mb-0">
            <i className="bi bi-clock-history me-2 fs-5" />
            <div>
              <strong>{expiryCount}</strong> unacknowledged expiry alert(s)
              require attention.
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default StockAlert;
