import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  checkInteractions,
  clearInteractionResults,
} from '../../store/slices/medicineSlice';
import SearchBar from '../common/SearchBar';

const severityColors = {
  minor: 'info',
  moderate: 'warning',
  major: 'danger',
  contraindicated: 'dark',
};

const DrugInteractionChecker = () => {
  const dispatch = useDispatch();
  const { interactionResults } = useSelector((state) => state.medicines);
  const [selectedMedicines, setSelectedMedicines] = useState([]);

  const handleAddMedicine = (medicine) => {
    if (!selectedMedicines.find((m) => m.id === medicine.id)) {
      setSelectedMedicines((prev) => [...prev, medicine]);
    }
  };

  const handleRemoveMedicine = (id) => {
    setSelectedMedicines((prev) => prev.filter((m) => m.id !== id));
    dispatch(clearInteractionResults());
  };

  const handleCheck = () => {
    if (selectedMedicines.length < 2) return;
    const ids = selectedMedicines.map((m) => m.id);
    dispatch(checkInteractions(ids));
  };

  const handleClear = () => {
    setSelectedMedicines([]);
    dispatch(clearInteractionResults());
  };

  return (
    <div className="card">
      <div className="card-header">
        <h5 className="mb-0">Drug Interaction Checker</h5>
      </div>
      <div className="card-body">
        <p className="text-muted">
          Add two or more medicines to check for known interactions.
        </p>

        <SearchBar
          onSelect={handleAddMedicine}
          placeholder="Search and add medicines..."
        />

        {/* Selected medicines */}
        {selectedMedicines.length > 0 && (
          <div className="mt-3">
            <h6>Selected Medicines ({selectedMedicines.length})</h6>
            <div className="d-flex flex-wrap gap-2 mb-3">
              {selectedMedicines.map((med) => (
                <span
                  key={med.id}
                  className="badge bg-primary d-flex align-items-center gap-1 p-2"
                >
                  {med.name} ({med.strength})
                  <button
                    type="button"
                    className="btn-close btn-close-white btn-sm"
                    onClick={() => handleRemoveMedicine(med.id)}
                    aria-label="Remove"
                  />
                </span>
              ))}
            </div>

            <div className="d-flex gap-2">
              <button
                className="btn btn-warning"
                onClick={handleCheck}
                disabled={selectedMedicines.length < 2}
              >
                <i className="bi bi-exclamation-triangle me-1" />
                Check Interactions
              </button>
              <button className="btn btn-outline-secondary" onClick={handleClear}>
                Clear All
              </button>
            </div>
          </div>
        )}

        {/* Results */}
        {interactionResults && (
          <div className="mt-4">
            {interactionResults.has_interactions ? (
              <>
                <div className="alert alert-warning">
                  <strong>{interactionResults.count} interaction(s) found!</strong>
                </div>
                {interactionResults.interactions.map((inter) => (
                  <div
                    key={inter.id}
                    className={`card border-${severityColors[inter.severity] || 'secondary'} mb-2`}
                  >
                    <div className="card-body">
                      <div className="d-flex justify-content-between">
                        <h6 className="card-title mb-1">
                          {inter.medicine_a_name} + {inter.medicine_b_name}
                        </h6>
                        <span
                          className={`badge bg-${severityColors[inter.severity] || 'secondary'}`}
                        >
                          {inter.severity_display}
                        </span>
                      </div>
                      <p className="card-text mb-1">
                        <strong>Effect:</strong> {inter.effect}
                      </p>
                      <p className="card-text mb-1">
                        <strong>Description:</strong> {inter.description}
                      </p>
                      <p className="card-text mb-0 text-primary">
                        <strong>Recommendation:</strong> {inter.recommendation}
                      </p>
                    </div>
                  </div>
                ))}
              </>
            ) : (
              <div className="alert alert-success">
                No known interactions found among the selected medicines.
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default DrugInteractionChecker;
