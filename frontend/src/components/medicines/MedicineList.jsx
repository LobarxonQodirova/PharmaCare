import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { Link } from 'react-router-dom';
import { fetchMedicines, deleteMedicine } from '../../store/slices/medicineSlice';

const MedicineList = () => {
  const dispatch = useDispatch();
  const { list, pagination, loading, error } = useSelector(
    (state) => state.medicines
  );

  const [filters, setFilters] = useState({
    page: 1,
    search: '',
    category: '',
    dosage_form: '',
    requires_prescription: '',
  });

  useEffect(() => {
    const params = {};
    Object.entries(filters).forEach(([key, val]) => {
      if (val !== '') params[key] = val;
    });
    dispatch(fetchMedicines(params));
  }, [dispatch, filters]);

  const handleFilterChange = (e) => {
    const { name, value } = e.target;
    setFilters((prev) => ({ ...prev, [name]: value, page: 1 }));
  };

  const handleDelete = (id, name) => {
    if (window.confirm(`Are you sure you want to delete "${name}"?`)) {
      dispatch(deleteMedicine(id));
    }
  };

  const handlePageChange = (page) => {
    setFilters((prev) => ({ ...prev, page }));
  };

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-3">
        <h4 className="mb-0">Medicines</h4>
        <Link to="/medicines/new" className="btn btn-primary">
          <i className="bi bi-plus-lg me-1" /> Add Medicine
        </Link>
      </div>

      {/* Filters */}
      <div className="row g-2 mb-3">
        <div className="col-md-4">
          <input
            type="text"
            className="form-control"
            placeholder="Search by name, NDC, or barcode..."
            name="search"
            value={filters.search}
            onChange={handleFilterChange}
          />
        </div>
        <div className="col-md-2">
          <select
            className="form-select"
            name="dosage_form"
            value={filters.dosage_form}
            onChange={handleFilterChange}
          >
            <option value="">All Forms</option>
            <option value="tablet">Tablet</option>
            <option value="capsule">Capsule</option>
            <option value="syrup">Syrup</option>
            <option value="injection">Injection</option>
            <option value="cream">Cream</option>
            <option value="drops">Drops</option>
            <option value="inhaler">Inhaler</option>
          </select>
        </div>
        <div className="col-md-2">
          <select
            className="form-select"
            name="requires_prescription"
            value={filters.requires_prescription}
            onChange={handleFilterChange}
          >
            <option value="">Rx & OTC</option>
            <option value="true">Rx Only</option>
            <option value="false">OTC Only</option>
          </select>
        </div>
      </div>

      {error && <div className="alert alert-danger">{error}</div>}

      {loading ? (
        <div className="text-center py-5">
          <div className="spinner-border text-primary" role="status">
            <span className="visually-hidden">Loading...</span>
          </div>
        </div>
      ) : (
        <>
          <div className="table-responsive">
            <table className="table table-hover align-middle">
              <thead className="table-light">
                <tr>
                  <th>Name</th>
                  <th>Generic Name</th>
                  <th>NDC</th>
                  <th>Form</th>
                  <th>Strength</th>
                  <th>Price</th>
                  <th>Rx</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {list.map((med) => (
                  <tr key={med.id}>
                    <td>
                      <Link to={`/medicines/${med.id}`} className="text-decoration-none">
                        {med.name}
                      </Link>
                    </td>
                    <td>{med.generic_name}</td>
                    <td><code>{med.ndc || med.sku}</code></td>
                    <td>{med.dosage_form}</td>
                    <td>{med.strength}</td>
                    <td>${med.unit_price}</td>
                    <td>
                      {med.requires_prescription ? (
                        <span className="badge bg-warning">Rx</span>
                      ) : (
                        <span className="badge bg-success">OTC</span>
                      )}
                    </td>
                    <td>
                      <span
                        className={`badge ${med.is_active ? 'bg-success' : 'bg-secondary'}`}
                      >
                        {med.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                    <td>
                      <Link
                        to={`/medicines/${med.id}/edit`}
                        className="btn btn-sm btn-outline-primary me-1"
                      >
                        Edit
                      </Link>
                      <button
                        className="btn btn-sm btn-outline-danger"
                        onClick={() => handleDelete(med.id, med.name)}
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
                {list.length === 0 && (
                  <tr>
                    <td colSpan="9" className="text-center text-muted py-4">
                      No medicines found.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          {pagination.totalPages > 1 && (
            <nav>
              <ul className="pagination justify-content-center">
                {Array.from({ length: pagination.totalPages }, (_, i) => i + 1).map(
                  (page) => (
                    <li
                      key={page}
                      className={`page-item ${page === pagination.currentPage ? 'active' : ''}`}
                    >
                      <button
                        className="page-link"
                        onClick={() => handlePageChange(page)}
                      >
                        {page}
                      </button>
                    </li>
                  )
                )}
              </ul>
            </nav>
          )}
        </>
      )}
    </div>
  );
};

export default MedicineList;
