import React, { useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { fetchMedicine, clearCurrentMedicine } from '../../store/slices/medicineSlice';

const MedicineDetail = () => {
  const { id } = useParams();
  const dispatch = useDispatch();
  const { currentMedicine: med, loading, error } = useSelector(
    (state) => state.medicines
  );

  useEffect(() => {
    dispatch(fetchMedicine(id));
    return () => dispatch(clearCurrentMedicine());
  }, [dispatch, id]);

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="spinner-border text-primary" role="status" />
      </div>
    );
  }

  if (error) return <div className="alert alert-danger">{error}</div>;
  if (!med) return <div className="text-muted">Medicine not found.</div>;

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-3">
        <h4>{med.name}</h4>
        <div>
          <Link to={`/medicines/${med.id}/edit`} className="btn btn-primary me-2">
            Edit
          </Link>
          <Link to="/medicines" className="btn btn-outline-secondary">
            Back to List
          </Link>
        </div>
      </div>

      <div className="row">
        {/* Basic Info */}
        <div className="col-md-6">
          <div className="card mb-3">
            <div className="card-header">Basic Information</div>
            <div className="card-body">
              <dl className="row mb-0">
                <dt className="col-sm-5">Generic Name</dt>
                <dd className="col-sm-7">{med.generic_name}</dd>
                <dt className="col-sm-5">Brand Name</dt>
                <dd className="col-sm-7">{med.brand_name || '-'}</dd>
                <dt className="col-sm-5">NDC</dt>
                <dd className="col-sm-7"><code>{med.ndc}</code></dd>
                <dt className="col-sm-5">Barcode</dt>
                <dd className="col-sm-7">{med.barcode || '-'}</dd>
                <dt className="col-sm-5">Category</dt>
                <dd className="col-sm-7">{med.category_name}</dd>
                <dt className="col-sm-5">Manufacturer</dt>
                <dd className="col-sm-7">{med.manufacturer_name}</dd>
                <dt className="col-sm-5">Dosage Form</dt>
                <dd className="col-sm-7">{med.dosage_form_display}</dd>
                <dt className="col-sm-5">Strength</dt>
                <dd className="col-sm-7">{med.strength}</dd>
                <dt className="col-sm-5">Schedule</dt>
                <dd className="col-sm-7">{med.schedule_display}</dd>
              </dl>
            </div>
          </div>
        </div>

        {/* Pricing & Stock */}
        <div className="col-md-6">
          <div className="card mb-3">
            <div className="card-header">Pricing &amp; Inventory</div>
            <div className="card-body">
              <dl className="row mb-0">
                <dt className="col-sm-5">Unit Cost</dt>
                <dd className="col-sm-7">${med.unit_cost}</dd>
                <dt className="col-sm-5">Unit Price</dt>
                <dd className="col-sm-7">${med.unit_price}</dd>
                <dt className="col-sm-5">Profit Margin</dt>
                <dd className="col-sm-7">{med.profit_margin}%</dd>
                <dt className="col-sm-5">Reorder Level</dt>
                <dd className="col-sm-7">{med.reorder_level} units</dd>
                <dt className="col-sm-5">Requires Rx</dt>
                <dd className="col-sm-7">
                  {med.requires_prescription ? 'Yes' : 'No'}
                </dd>
                <dt className="col-sm-5">Interactions</dt>
                <dd className="col-sm-7">
                  {med.interaction_count > 0 ? (
                    <span className="badge bg-warning">
                      {med.interaction_count} known
                    </span>
                  ) : (
                    <span className="text-muted">None recorded</span>
                  )}
                </dd>
              </dl>
            </div>
          </div>
        </div>

        {/* Clinical Info */}
        <div className="col-12">
          <div className="card mb-3">
            <div className="card-header">Clinical Information</div>
            <div className="card-body">
              {med.description && (
                <div className="mb-3">
                  <strong>Description:</strong>
                  <p className="mb-0">{med.description}</p>
                </div>
              )}
              {med.contraindications && (
                <div className="mb-3">
                  <strong>Contraindications:</strong>
                  <p className="mb-0 text-danger">{med.contraindications}</p>
                </div>
              )}
              {med.side_effects && (
                <div className="mb-3">
                  <strong>Side Effects:</strong>
                  <p className="mb-0">{med.side_effects}</p>
                </div>
              )}
              {med.storage_conditions && (
                <div>
                  <strong>Storage:</strong>
                  <p className="mb-0">{med.storage_conditions}</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Dosage Info */}
        {med.dosages && med.dosages.length > 0 && (
          <div className="col-12">
            <div className="card mb-3">
              <div className="card-header">Dosage Information</div>
              <div className="card-body p-0">
                <table className="table table-sm mb-0">
                  <thead className="table-light">
                    <tr>
                      <th>Age Group</th>
                      <th>Dosage</th>
                      <th>Frequency</th>
                      <th>Duration</th>
                      <th>Max Daily</th>
                      <th>Instructions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {med.dosages.map((d) => (
                      <tr key={d.id}>
                        <td>{d.age_group_display}</td>
                        <td>{d.dosage_amount}</td>
                        <td>{d.frequency}</td>
                        <td>{d.duration || '-'}</td>
                        <td>{d.max_daily_dose || '-'}</td>
                        <td>{d.instructions || '-'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default MedicineDetail;
