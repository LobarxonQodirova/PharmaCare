import React, { useState, useEffect } from 'react';
import { useDispatch } from 'react-redux';
import { createBatch } from '../../store/slices/inventorySlice';
import inventoryApi from '../../api/inventoryApi';
import SearchBar from '../common/SearchBar';

const PurchaseOrderForm = ({ onSuccess }) => {
  const dispatch = useDispatch();
  const [suppliers, setSuppliers] = useState([]);
  const [selectedMedicine, setSelectedMedicine] = useState(null);
  const [errors, setErrors] = useState({});

  const [form, setForm] = useState({
    medicine: '',
    batch_number: '',
    manufacture_date: '',
    expiry_date: '',
    quantity_received: '',
    cost_per_unit: '',
    supplier: '',
    notes: '',
  });

  useEffect(() => {
    inventoryApi
      .listSuppliers({ compact: true, page_size: 100 })
      .then((res) => setSuppliers(res.data.results || res.data));
  }, []);

  const handleMedicineSelect = (med) => {
    setSelectedMedicine(med);
    setForm((prev) => ({
      ...prev,
      medicine: med.id,
      cost_per_unit: med.unit_price || '',
    }));
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrors({});

    const payload = {
      ...form,
      quantity_received: parseInt(form.quantity_received, 10),
      quantity_remaining: parseInt(form.quantity_received, 10),
    };

    try {
      await dispatch(createBatch(payload)).unwrap();
      setForm({
        medicine: '',
        batch_number: '',
        manufacture_date: '',
        expiry_date: '',
        quantity_received: '',
        cost_per_unit: '',
        supplier: '',
        notes: '',
      });
      setSelectedMedicine(null);
      if (onSuccess) onSuccess();
    } catch (err) {
      if (typeof err === 'object') setErrors(err);
    }
  };

  return (
    <div className="card">
      <div className="card-header">
        <h5 className="mb-0">Receive New Stock / Purchase Order</h5>
      </div>
      <div className="card-body">
        <form onSubmit={handleSubmit}>
          <div className="mb-3">
            <label className="form-label">Medicine</label>
            <SearchBar
              onSelect={handleMedicineSelect}
              placeholder="Search medicine to receive..."
            />
            {selectedMedicine && (
              <div className="mt-2 text-success small">
                Selected: {selectedMedicine.name} ({selectedMedicine.strength})
              </div>
            )}
          </div>

          <div className="row g-3">
            <div className="col-md-4">
              <label className="form-label">Batch Number</label>
              <input
                type="text"
                className={`form-control ${errors.batch_number ? 'is-invalid' : ''}`}
                name="batch_number"
                value={form.batch_number}
                onChange={handleChange}
                required
              />
              {errors.batch_number && (
                <div className="invalid-feedback">{errors.batch_number}</div>
              )}
            </div>
            <div className="col-md-4">
              <label className="form-label">Manufacture Date</label>
              <input
                type="date"
                className="form-control"
                name="manufacture_date"
                value={form.manufacture_date}
                onChange={handleChange}
                required
              />
            </div>
            <div className="col-md-4">
              <label className="form-label">Expiry Date</label>
              <input
                type="date"
                className="form-control"
                name="expiry_date"
                value={form.expiry_date}
                onChange={handleChange}
                required
              />
            </div>
          </div>

          <div className="row g-3 mt-1">
            <div className="col-md-4">
              <label className="form-label">Quantity</label>
              <input
                type="number"
                min="1"
                className="form-control"
                name="quantity_received"
                value={form.quantity_received}
                onChange={handleChange}
                required
              />
            </div>
            <div className="col-md-4">
              <label className="form-label">Cost Per Unit ($)</label>
              <input
                type="number"
                step="0.01"
                min="0"
                className="form-control"
                name="cost_per_unit"
                value={form.cost_per_unit}
                onChange={handleChange}
                required
              />
            </div>
            <div className="col-md-4">
              <label className="form-label">Supplier</label>
              <select
                className="form-select"
                name="supplier"
                value={form.supplier}
                onChange={handleChange}
              >
                <option value="">Select Supplier</option>
                {suppliers.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.name}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="mt-3">
            <label className="form-label">Notes</label>
            <textarea
              className="form-control"
              rows="2"
              name="notes"
              value={form.notes}
              onChange={handleChange}
            />
          </div>

          <button type="submit" className="btn btn-primary mt-3">
            <i className="bi bi-box-arrow-in-down me-1" />
            Receive Stock
          </button>
        </form>
      </div>
    </div>
  );
};

export default PurchaseOrderForm;
