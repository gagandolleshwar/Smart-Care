import React, { useState, useEffect } from 'react';
import axios from 'axios';

const DoctorDashboard = () => {
    const [availabilities, setAvailabilities] = useState([]);
    const [startTime, setStartTime] = useState('');
    const [endTime, setEndTime] = useState('');

    const fetchAvailabilities = async () => {
        try {
            const token = localStorage.getItem('token');
            const response = await axios.get('/doctors/availability', {
                headers: { Authorization: `Bearer ${token}` }
            });
            setAvailabilities(response.data);
        } catch (error) {
            console.error('Failed to fetch availabilities:', error);
        }
    };

    useEffect(() => {
        fetchAvailabilities();
    }, []);

    const handleAddAvailability = async (e) => {
        e.preventDefault();
        try {
            const token = localStorage.getItem('token');
            await axios.post('/doctors/availability', { start_time: startTime, end_time: endTime }, {
                headers: { Authorization: `Bearer ${token}` }
            });
            fetchAvailabilities();
            setStartTime('');
            setEndTime('');
        } catch (error) {
            console.error('Failed to add availability:', error);
        }
    };

    const handleDeleteAvailability = async (id) => {
        try {
            const token = localStorage.getItem('token');
            await axios.delete(`/doctors/availability/${id}`, {
                headers: { Authorization: `Bearer ${token}` }
            });
            fetchAvailabilities();
        } catch (error) {
            console.error('Failed to delete availability:', error);
        }
    };

    return (
        <div>
            <h2>Doctor Dashboard</h2>
            <h3>My Availabilities</h3>
            <ul>
                {availabilities.map(avail => (
                    <li key={avail.id}>
                        {new Date(avail.start_time).toLocaleString()} - {new Date(avail.end_time).toLocaleString()}
                        <button onClick={() => handleDeleteAvailability(avail.id)}>Delete</button>
                    </li>
                ))}
            </ul>

            <h3>Add New Availability</h3>
            <form onSubmit={handleAddAvailability}>
                <div>
                    <label>Start Time:</label>
                    <input type="datetime-local" value={startTime} onChange={(e) => setStartTime(e.target.value)} required />
                </div>
                <div>
                    <label>End Time:</label>
                    <input type="datetime-local" value={endTime} onChange={(e) => setEndTime(e.target.value)} required />
                </div>
                <button type="submit">Add Availability</button>
            </form>
        </div>
    );
};

export default DoctorDashboard;
