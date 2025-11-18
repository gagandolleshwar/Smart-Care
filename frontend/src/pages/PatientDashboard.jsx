import React, { useState, useEffect } from 'react';
import axios from 'axios';

const PatientDashboard = () => {
    const [availabilities, setAvailabilities] = useState([]);
    const [myAppointments, setMyAppointments] = useState([]);

    const fetchAvailabilities = async () => {
        try {
            const token = localStorage.getItem('token');
            const response = await axios.get('/availability', {
                headers: { Authorization: `Bearer ${token}` }
            });
            setAvailabilities(response.data);
        } catch (error) {
            console.error('Failed to fetch availabilities:', error);
        }
    };

    const fetchMyAppointments = async () => {
        try {
            const token = localStorage.getItem('token');
            const response = await axios.get('/appointments', {
                headers: { Authorization: `Bearer ${token}` }
            });
            setMyAppointments(response.data);
        } catch (error) {
            console.error('Failed to fetch appointments:', error);
        }
    };

    useEffect(() => {
        fetchAvailabilities();
        fetchMyAppointments();
    }, []);

    const handleBookAppointment = async (availabilityId, startTime) => {
        try {
            const token = localStorage.getItem('token');
            await axios.post('/appointments', { availability_id: availabilityId, appointment_time: startTime }, {
                headers: { Authorization: `Bearer ${token}` }
            });
            fetchAvailabilities();
            fetchMyAppointments();
        } catch (error) {
            console.error('Failed to book appointment:', error);
        }
    };

    const handleCancelAppointment = async (id) => {
        try {
            const token = localStorage.getItem('token');
            await axios.delete(`/appointments/${id}`, {
                headers: { Authorization: `Bearer ${token}` }
            });
            fetchAvailabilities();
            fetchMyAppointments();
        } catch (error) {
            console.error('Failed to cancel appointment:', error);
        }
    };

    return (
        <div>
            <h2>Patient Dashboard</h2>
            <h3>Available Appointments</h3>
            <ul>
                {availabilities.map(avail => (
                    <li key={avail.id}>
                        Dr. ID: {avail.doctor_id} | {new Date(avail.start_time).toLocaleString()} - {new Date(avail.end_time).toLocaleString()}
                        <button onClick={() => handleBookAppointment(avail.id, avail.start_time)}>Book</button>
                    </li>
                ))}
            </ul>

            <h3>My Appointments</h3>
            <ul>
                {myAppointments.map(appt => (
                    <li key={appt.id}>
                        {new Date(appt.appointment_time).toLocaleString()}
                        <button onClick={() => handleCancelAppointment(appt.id)}>Cancel</button>
                    </li>
                ))}
            </ul>
        </div>
    );
};

export default PatientDashboard;
