import React, { useState, useEffect } from 'react';
import { locationAPI } from '../api';
import './LocationSelector.css';

function LocationSelector({ userId, onSelectLocation, onClose }) {
  const [locations, setLocations] = useState([]);
  const [showAddForm, setShowAddForm] = useState(false);
  const [loading, setLoading] = useState(false);
  const [newLocation, setNewLocation] = useState({
    address: '',
    city: '',
    pincode: '',
    landmark: '',
    address_type: 'home'
  });

  useEffect(() => {
    loadUserLocations();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [userId]);

  const loadUserLocations = async () => {
    try {
      const data = await locationAPI.getUserLocations(userId);
      setLocations(data);
    } catch (err) {
      console.log('No saved locations yet');
      setShowAddForm(true);
    }
  };

  const handleAddLocation = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      // Geocode the address first
      const geoData = await locationAPI.geocodeAddress(
        `${newLocation.address}, ${newLocation.city}`
      );

      const locationData = {
        user_id: userId,
        address: newLocation.address,
        latitude: geoData.latitude,
        longitude: geoData.longitude,
        city: newLocation.city,
        pincode: newLocation.pincode,
        landmark: newLocation.landmark,
        address_type: newLocation.address_type
      };

      const savedLocation = await locationAPI.addLocation(locationData);
      setLocations([...locations, savedLocation]);
      setShowAddForm(false);
      setNewLocation({
        address: '',
        city: '',
        pincode: '',
        landmark: '',
        address_type: 'home'
      });
    } catch (err) {
      alert('Failed to add location: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleSelectLocation = (location) => {
    onSelectLocation(location);
  };

  const handleDeleteLocation = async (locationId) => {
    if (window.confirm('Delete this location?')) {
      try {
        await locationAPI.deleteLocation(locationId);
        setLocations(locations.filter(loc => loc.location_id !== locationId));
      } catch (err) {
        alert('Failed to delete location');
      }
    }
  };

  return (
    <div className="modal-overlay">
      <div className="location-modal">
        <div className="modal-header">
          <h2>📍 Select Delivery Location</h2>
          <button className="close-btn" onClick={onClose}>✕</button>
        </div>

        <div className="modal-content">
          {!showAddForm && locations.length > 0 && (
            <>
              <div className="locations-list">
                {locations.map(location => (
                  <div key={location.location_id} className="location-card">
                    <div className="location-info" onClick={() => handleSelectLocation(location)}>
                      <div className="location-type">
                        {location.address_type === 'home' && '🏠'}
                        {location.address_type === 'work' && '💼'}
                        {location.address_type === 'other' && '📍'}
                        <strong>{location.address_type.toUpperCase()}</strong>
                      </div>
                      <p className="location-address">{location.address}</p>
                      <p className="location-details">
                        {location.city} - {location.pincode}
                      </p>
                      {location.landmark && (
                        <p className="location-landmark">Near: {location.landmark}</p>
                      )}
                    </div>
                    <button
                      className="delete-btn"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDeleteLocation(location.location_id);
                      }}
                    >
                      🗑️
                    </button>
                  </div>
                ))}
              </div>
              <button
                className="btn-secondary"
                onClick={() => setShowAddForm(true)}
              >
                + Add New Location
              </button>
            </>
          )}

          {(showAddForm || locations.length === 0) && (
            <form onSubmit={handleAddLocation} className="location-form">
              <div className="form-group">
                <label>Address Type</label>
                <select
                  value={newLocation.address_type}
                  onChange={(e) => setNewLocation({ ...newLocation, address_type: e.target.value })}
                >
                  <option value="home">🏠 Home</option>
                  <option value="work">💼 Work</option>
                  <option value="other">📍 Other</option>
                </select>
              </div>

              <div className="form-group">
                <label>Complete Address *</label>
                <textarea
                  value={newLocation.address}
                  onChange={(e) => setNewLocation({ ...newLocation, address: e.target.value })}
                  placeholder="Flat, Building, Street"
                  required
                  rows="3"
                />
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>City *</label>
                  <input
                    type="text"
                    value={newLocation.city}
                    onChange={(e) => setNewLocation({ ...newLocation, city: e.target.value })}
                    placeholder="City"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Pincode *</label>
                  <input
                    type="text"
                    value={newLocation.pincode}
                    onChange={(e) => setNewLocation({ ...newLocation, pincode: e.target.value })}
                    placeholder="560001"
                    required
                  />
                </div>
              </div>

              <div className="form-group">
                <label>Landmark (Optional)</label>
                <input
                  type="text"
                  value={newLocation.landmark}
                  onChange={(e) => setNewLocation({ ...newLocation, landmark: e.target.value })}
                  placeholder="Near famous landmark"
                />
              </div>

              <div className="form-actions">
                {locations.length > 0 && (
                  <button
                    type="button"
                    className="btn-secondary"
                    onClick={() => setShowAddForm(false)}
                  >
                    Cancel
                  </button>
                )}
                <button type="submit" disabled={loading} className="btn-primary">
                  {loading ? 'Saving...' : 'Save Location'}
                </button>
              </div>
            </form>
          )}
        </div>
      </div>
    </div>
  );
}

export default LocationSelector;
