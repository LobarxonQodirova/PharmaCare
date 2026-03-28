import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchStock, fetchLowStock } from '../../store/slices/inventorySlice';

const StockList = () => {
  const dispatch = useDispatch();
  const { stock, lowStockItems, loading, error } = useSelector(
    (state) => state.inventory
  );
  const [view, setView] = useState('all');

  useEffect(() => {
    dispatch(fetchStock());
    dispatch(fetchLowStock());
  }, [dispatch]);

  const displayItems = view === 'low' ? lowStockItems : stock;

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-3">
        <h5 className="mb-0">Stock Overview</h5>
        <div className="btn-group">
          <button
            className={`btn btn-sm ${view === 'all' ? 'btn-primary' : 'btn-outline-primary'}`}
            onClick={() => setView('all')}
          >
            All Stock
          </button>
          <button
            className={`btn btn-sm ${view === 'low' ? 'btn-danger' : 'btn-outline-danger'}`}
            onClick={() => setView('low')}
          >
            Low Stock ({lowStockItems.length})
          </button>
        </div>
      </div>

      {error && <div className="alert alert-danger">{error}</div>}

      {loading ? (
        <div className="text-center py-4">
          <div className="spinner-border text-primary" role="status" />
        </div>
      ) : (
        <div className="table-responsive">
          <table className="table table-hover table-sm align-middle">
            <thead className="table-light">
              <tr>
                <th>Medicine</th>
                <th>Batch</th>
                <th>Expiry</th>
                <th>Quantity</th>
                <th>Location</th>
                <th>Last Counted</th>
              </tr>
            </thead>
            <tbody>
              {displayItems.map((item, idx) => (
                <tr
                  key={item.id || idx}
                  className={
                    (item.quantity || 0) === 0
                      ? 'table-danger'
                      : (item.is_low_stock ? 'table-warning' : '')
                  }
                >
                  <td>{item.medicine_name || item.name}</td>
                  <td>{item.batch_number || '-'}</td>
                  <td>{item.batch_expiry || '-'}</td>
                  <td>
                    <strong>{item.quantity ?? item.total_stock ?? 0}</strong>
                  </td>
                  <td>{item.location || '-'}</td>
                  <td>
                    {item.last_counted
                      ? new Date(item.last_counted).toLocaleDateString()
                      : 'Never'}
                  </td>
                </tr>
              ))}
              {displayItems.length === 0 && (
                <tr>
                  <td colSpan="6" className="text-center text-muted py-3">
                    {view === 'low'
                      ? 'No low-stock items. All good!'
                      : 'No stock records found.'}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default StockList;
