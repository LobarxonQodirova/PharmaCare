import React from 'react';

const Footer = () => {
  const year = new Date().getFullYear();

  return (
    <footer className="bg-light border-top py-3 mt-auto">
      <div className="container-fluid">
        <div className="row align-items-center">
          <div className="col-md-6">
            <span className="text-muted small">
              PharmaCare Pharmacy Management System &copy; {year}
            </span>
          </div>
          <div className="col-md-6 text-md-end">
            <span className="text-muted small">
              Built with Django &amp; React &middot; v1.0.0
            </span>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
