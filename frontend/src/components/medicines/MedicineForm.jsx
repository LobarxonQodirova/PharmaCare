import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate, useParams } from 'react-router-dom';
import {
  createMedicine,
  updateMedicine,
  fetchMedicine,
  clearCurrentMedicine,
} from '../../store/slices/medicineSlice';
import medicineApi from '../../api/medicineApi';

const emptyForm = {
  name: '',
  generic_name: '',
  brand_name: '',
  ndc: '',
  barcode: '',
  category: '',
  manufacturer: '',
  dosage_form: 'tablet',
  strength: '',
  route_of_administration: 'Oral',
  schedule_class: 'OTC',
  unit_cost: '',
  unit_price: '',
  reorder_level: 10,
  storage_conditions: '',
  contraindications: '',
  side_effects: '',
  description: '',
  requires_prescription: false,
  is_active: true,
};

const MedicineForm = () => {
  const { id } = useParams();
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const isEdit = Boolean(id);

  const { currentMedicine, loading } = useSelector((state) => state.medicines);
  const [form, setForm] = useState(emptyForm);
  const [categories, setCategories] = useState([]);
  const [manufacturers, setManufacturers] = useState([]);
  const [errors, setErrors] = useState({});

  useEffect(() => {
    medicineApi.listCategories({ page_size: 100 }).then((res) => {
      setCategories(res.data.results || res.data);
    });
    medicineApi.listManufacturers({ compact: true, page_size: 100 }).then((res) => {
      setManufacturers(res.data.results || res.data);
    });
  }, []);

  useEffect(() => {
    if (isEdit) {
      dispatch(fetchMedicine(id));
    }
    return () => dispatch(clearCurrentMedicine());
  }, [dispatch, id, isEdit]);

  useEffect(() => {
    if (isEdit && currentMedicine) {
      setForm({
        name: currentMedicine.name || '',
        generic_name: currentMedicine.generic_name || '',
        brand_name: currentMedicine.brand_name || '',
        ndc: currentMedicine.ndc || '',
        barcode: currentMedicine.barcode || '',
        category: currentMedicine.category || '',
        manufacturer: currentMedicine.manufacturer || '',
        dosage_form: currentMedicine.dosage_form || 'tablet',
        strength: currentMedicine.strength || '',
        route_of_administration: currentMedicine.route_of_administration || 'Oral',
        schedule_class: currentMedicine.schedule_class || 'OTC',
        unit_cost: currentMedicine.unit_cost || '',
        unit_price: currentMedicine.unit_price || '',
        reorder_level: currentMedicine.reorder_level || 10,
        storage_conditions: currentMedicine.storage_conditions || '',
        contraindications: currentMedicine.contraindications || '',
        side_effects: currentMedicine.side_effects || '',
        description: currentMedicine.description || '',
        requires_prescription: currentMedicine.requires_prescription || false,
        is_active: currentMedicine.is_active !== undefined ? currentMedicine.is_active : true,
      });
    }
  }, [isEdit, currentMedicine]);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setForm((prev) => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrors({});

    try {
      if (isEdit) {
        await dispatch(updateMedicine({ id, data: form })).unwrap();
      } else {
        await dispatch(createMedicine(form)).unwrap();
      }
      navigate('/medicines');
    } catch (err) {
      if (typeof err === 'object') setErrors(err);
    }
  };

  return (
    <div>
      <h4 className="mb-3">{isEdit ? 'Edit Medicine' : 'Add New Medicine'}</h4>

      <form onSubmit={handleSubmit}>
        <div className="row">
          {/* Left column */}
          <div className="col-md-6">
            <div className="card mb-3">
              <div className="card-header">Basic Information</div>
              <div className="card-body">
                {['name', 'generic_name', 'brand_name', 'ndc', 'barcode', 'strength'].map(
                  (field) => (
                    <div className="mb-3" key={field}>
                      <label className="form-label text-capitalize">
                        {field.replace(/_/g, ' ')}
                      </label>
                      <input
                        type="text"
                        className={`form-control ${errors[field] ? 'is-invalid' : ''}`}
                        name={field}
                        value={form[field]}
                        onChange={handleChange}
                      />
                      {errors[field] && (
                        <div className="invalid-feedback">{errors[field]}</div>
                      )}
                    </div>
                  )
                )}

                <div className="mb-3">
                  <label className="form-label">Category</label>
                  <select
                    className="form-select"
                    name="category"
                    value={form.category}
                    onChange={handleChange}
                  >
                    <option value="">Select Category</option>
                    {categories.map((c) => (
                      <option key={c.id} value={c.id}>{c.name}</option>
                    ))}
                  </select>
                </div>

                <div className="mb-3">
                  <label className="form-label">Manufacturer</label>
                  <select
                    className="form-select"
                    name="manufacturer"
                    value={form.manufacturer}
                    onChange={handleChange}
                  >
                    <option value="">Select Manufacturer</option>
                    {manufacturers.map((m) => (
                      <option key={m.id} value={m.id}>{m.name}</option>
                    ))}
                  </select>
                </div>
              </div>
            </div>
          </div>

          {/* Right column */}
          <div className="col-md-6">
            <div className="card mb-3">
              <div className="card-header">Classification &amp; Pricing</div>
              <div className="card-body">
                <div className="row g-3 mb-3">
                  <div className="col-6">
                    <label className="form-label">Dosage Form</label>
                    <select className="form-select" name="dosage_form" value={form.dosage_form} onChange={handleChange}>
                      {['tablet','capsule','syrup','injection','cream','ointment','drops','inhaler','suspension','powder','gel','patch','suppository','solution','spray','other'].map(f => (
                        <option key={f} value={f}>{f.charAt(0).toUpperCase()+f.slice(1)}</option>
                      ))}
                    </select>
                  </div>
                  <div className="col-6">
                    <label className="form-label">Schedule</label>
                    <select className="form-select" name="schedule_class" value={form.schedule_class} onChange={handleChange}>
                      <option value="OTC">OTC</option>
                      <option value="Rx">Rx</option>
                      <option value="C-II">Schedule II</option>
                      <option value="C-III">Schedule III</option>
                      <option value="C-IV">Schedule IV</option>
                      <option value="C-V">Schedule V</option>
                    </select>
                  </div>
                </div>

                <div className="row g-3 mb-3">
                  <div className="col-4">
                    <label className="form-label">Unit Cost ($)</label>
                    <input type="number" step="0.01" className="form-control" name="unit_cost" value={form.unit_cost} onChange={handleChange} />
                  </div>
                  <div className="col-4">
                    <label className="form-label">Unit Price ($)</label>
                    <input type="number" step="0.01" className="form-control" name="unit_price" value={form.unit_price} onChange={handleChange} />
                  </div>
                  <div className="col-4">
                    <label className="form-label">Reorder Level</label>
                    <input type="number" className="form-control" name="reorder_level" value={form.reorder_level} onChange={handleChange} />
                  </div>
                </div>

                <div className="form-check mb-3">
                  <input type="checkbox" className="form-check-input" name="requires_prescription" checked={form.requires_prescription} onChange={handleChange} id="rxCheck" />
                  <label className="form-check-label" htmlFor="rxCheck">Requires Prescription</label>
                </div>

                <div className="form-check mb-3">
                  <input type="checkbox" className="form-check-input" name="is_active" checked={form.is_active} onChange={handleChange} id="activeCheck" />
                  <label className="form-check-label" htmlFor="activeCheck">Active</label>
                </div>
              </div>
            </div>

            <div className="card mb-3">
              <div className="card-header">Clinical Notes</div>
              <div className="card-body">
                <div className="mb-3">
                  <label className="form-label">Description</label>
                  <textarea className="form-control" rows="2" name="description" value={form.description} onChange={handleChange} />
                </div>
                <div className="mb-3">
                  <label className="form-label">Contraindications</label>
                  <textarea className="form-control" rows="2" name="contraindications" value={form.contraindications} onChange={handleChange} />
                </div>
                <div className="mb-3">
                  <label className="form-label">Side Effects</label>
                  <textarea className="form-control" rows="2" name="side_effects" value={form.side_effects} onChange={handleChange} />
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="d-flex gap-2">
          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? 'Saving...' : isEdit ? 'Update Medicine' : 'Create Medicine'}
          </button>
          <button type="button" className="btn btn-outline-secondary" onClick={() => navigate('/medicines')}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
};

export default MedicineForm;
