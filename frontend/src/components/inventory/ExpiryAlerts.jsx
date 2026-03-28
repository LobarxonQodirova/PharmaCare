import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  fetchExpiryAlerts,
  fetchAlertSummary,
  acknowledgeAlert,
} from '../../store/slices/inventorySlice';

const severityBadge = {
  low: 'bg-info',
  medium: 'bg-warning text-dark',
  high: 'bg-orange',
  critical: 'bg-danger',
  expired: 'bg-dark',
};

const ExpiryAlerts = () => {
  const dispatch = useDispatch();
  const { expiryAlerts, alertSummary, loading } = useSelector(
    (state) => state.inventory
  );

  useEffect(() => {
    dispatch(fetchExpiryAlerts({ is_acknowledged: false }));
    dispatch(fetchAlertSummary());
  }, [dispatch]);

  const handleAcknowledge = (id) => {
    dispatch(acknowledgeAlert({ id, notes: '' }));
  };

  return (
    <div>
      <h5 className="mb-3">Expiry Alerts</h5>

      {/* Summary cards */}
      {alertSummary && (
        <div className="row g-3 mb-4">
          <div className="col-md-3">
            <div className="card border-danger">
              <div className="card-body text-center">
                <h3 className="text-danger">{alertSummary.unacknowledged_total}</h3>
                <small className="text-muted">Unacknowledged</small>
              </div>
            </div>
          </div>
          {alertSummary.by_severity?.map((s) => (
            <div key={s.severity} className="col-md-3">
              <div className="card">
                <div className="card-body text-center">
                  <h3>{s.count}</h3>
                  <small className="text-muted text-capitalize">{s.severity}</small>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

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
                <th>Expiry Date</th>
                <th>Days Left</th>
                <th>Severity</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {expiryAlerts.map((alert) => (
                <tr key={alert.id}>
                  <td>{alert.medicine_name}</td>
                  <td>{alert.batch_number}</td>
                  <td>{alert.expiry_date}</td>
                  <td>
                    <strong
                      className={
                        alert.days_until_expiry <= 7
                          ? 'text-danger'
                          : alert.days_until_expiry <= 30
                          ? 'text-warning'
                          : ''
                      }
                    >
                      {alert.days_until_expiry}
                    </strong>
                  </td>
                  <td>
                    <span
                      className={`badge ${
                        severityBadge[alert.severity] || 'bg-secondary'
                      }`}
                    >
                      {alert.severity_display}
                    </span>
                  </td>
                  <td>
                    {!alert.is_acknowledged && (
                      <button
                        className="btn btn-sm btn-outline-success"
                        onClick={() => handleAcknowledge(alert.id)}
                      >
                        Acknowledge
                      </button>
                    )}
                  </td>
                </tr>
              ))}
              {expiryAlerts.length === 0 && (
                <tr>
                  <td colSpan="6" className="text-center text-muted py-3">
                    No pending expiry alerts.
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

export default ExpiryAlerts;
