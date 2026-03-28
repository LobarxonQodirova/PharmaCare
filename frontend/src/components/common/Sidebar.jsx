import React from 'react';
import { NavLink } from 'react-router-dom';
import { useSelector } from 'react-redux';

const menuItems = [
  { path: '/', label: 'Dashboard', icon: 'bi-speedometer2', roles: null },
  { path: '/medicines', label: 'Medicines', icon: 'bi-capsule', roles: null },
  { path: '/inventory', label: 'Inventory', icon: 'bi-box-seam', roles: null },
  {
    path: '/prescriptions',
    label: 'Prescriptions',
    icon: 'bi-file-earmark-medical',
    roles: null,
  },
  { path: '/sales', label: 'Point of Sale', icon: 'bi-cart3', roles: null },
  { path: '/customers', label: 'Customers', icon: 'bi-people', roles: null },
  {
    path: '/reports',
    label: 'Reports',
    icon: 'bi-graph-up',
    roles: ['admin', 'pharmacist'],
  },
];

const Sidebar = () => {
  const { user } = useSelector((state) => state.auth);

  const visibleItems = menuItems.filter((item) => {
    if (!item.roles) return true;
    return item.roles.includes(user?.role);
  });

  return (
    <aside className="sidebar bg-dark text-white vh-100 p-3" style={{ width: 240 }}>
      <div className="mb-4 text-center">
        <h5 className="text-white mb-0">PharmaCare</h5>
        <small className="text-muted">Pharmacy Management</small>
      </div>

      <nav className="nav flex-column">
        {visibleItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            end={item.path === '/'}
            className={({ isActive }) =>
              `nav-link text-white py-2 px-3 rounded mb-1 ${
                isActive ? 'bg-primary' : 'hover-bg-secondary'
              }`
            }
          >
            <i className={`bi ${item.icon} me-2`} />
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="mt-auto pt-4 border-top border-secondary">
        <div className="small text-muted">
          Logged in as
          <div className="text-white">{user?.first_name} {user?.last_name}</div>
          <div className="text-info">{user?.role_display || user?.role}</div>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
