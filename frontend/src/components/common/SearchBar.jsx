import React, { useState, useCallback, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { searchMedicines, clearSearchResults } from '../../store/slices/medicineSlice';

const SearchBar = ({ onSelect, placeholder = 'Search medicines...' }) => {
  const dispatch = useDispatch();
  const { searchResults } = useSelector((state) => state.medicines);

  const [query, setQuery] = useState('');
  const [showDropdown, setShowDropdown] = useState(false);
  const wrapperRef = useRef(null);
  const debounceRef = useRef(null);

  // Close dropdown on outside click
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target)) {
        setShowDropdown(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleChange = useCallback(
    (e) => {
      const value = e.target.value;
      setQuery(value);

      if (debounceRef.current) clearTimeout(debounceRef.current);

      if (value.length >= 2) {
        debounceRef.current = setTimeout(() => {
          dispatch(searchMedicines(value));
          setShowDropdown(true);
        }, 300);
      } else {
        dispatch(clearSearchResults());
        setShowDropdown(false);
      }
    },
    [dispatch]
  );

  const handleSelect = (medicine) => {
    setQuery(medicine.name);
    setShowDropdown(false);
    dispatch(clearSearchResults());
    if (onSelect) onSelect(medicine);
  };

  const handleClear = () => {
    setQuery('');
    dispatch(clearSearchResults());
    setShowDropdown(false);
  };

  return (
    <div className="position-relative" ref={wrapperRef}>
      <div className="input-group">
        <span className="input-group-text bg-white border-end-0">
          <i className="bi bi-search text-muted" />
        </span>
        <input
          type="text"
          className="form-control border-start-0"
          placeholder={placeholder}
          value={query}
          onChange={handleChange}
          onFocus={() => {
            if (searchResults.length > 0) setShowDropdown(true);
          }}
        />
        {query && (
          <button
            className="btn btn-outline-secondary"
            type="button"
            onClick={handleClear}
          >
            <i className="bi bi-x" />
          </button>
        )}
      </div>

      {showDropdown && searchResults.length > 0 && (
        <ul
          className="list-group position-absolute w-100 shadow-sm"
          style={{ zIndex: 1050, maxHeight: 300, overflowY: 'auto' }}
        >
          {searchResults.map((med) => (
            <li
              key={med.id}
              className="list-group-item list-group-item-action d-flex justify-content-between align-items-center"
              role="button"
              onClick={() => handleSelect(med)}
            >
              <div>
                <strong>{med.name}</strong>
                <br />
                <small className="text-muted">
                  {med.generic_name} &middot; {med.strength} &middot;{' '}
                  {med.dosage_form}
                </small>
              </div>
              <div className="text-end">
                <span className="badge bg-primary">${med.unit_price}</span>
                {med.requires_prescription && (
                  <span className="badge bg-warning ms-1">Rx</span>
                )}
              </div>
            </li>
          ))}
        </ul>
      )}

      {showDropdown && searchResults.length === 0 && query.length >= 2 && (
        <div
          className="position-absolute w-100 bg-white border rounded p-3 text-center text-muted"
          style={{ zIndex: 1050 }}
        >
          No medicines found for &ldquo;{query}&rdquo;
        </div>
      )}
    </div>
  );
};

export default SearchBar;
