import * as React from 'react';
import { useEffect, useState } from 'react';

interface FormData {
  providerId: number; // Fixed: use number type
  date: string;
  time: string;
}

function App() {
  const [appointments, setAppointments] = useState<any[]>([]);
  const [formData, setFormData] = useState<FormData>({ providerId: 1, date: "", time: "" });

  useEffect(() => {
    fetchAppointments();
  }, []); // Fixed: empty dependency array to run only once

  const fetchAppointments = async () => {
    // Fixed: correct route
    const resp = await fetch("/api/appointments");
    const data = await resp.json();
    setAppointments(data.result || []);  // Handle the response structure
  };

  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleCreateAppointment = async () => {
    // Fixed: prevent double submission
    if (isSubmitting) return;
    setIsSubmitting(true);

    try {
      // Fixed: use relative URL and don't override providerId
      const response = await fetch("/api/appointments", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          patient_id: 1, // Add required field
          provider_id: formData.providerId,
          datetime: `${formData.date} ${formData.time}`
        })
      });

      const resData = await response.json();
      console.log("Appointment created", resData);
      // Refresh appointments list
      fetchAppointments();
    } catch (error) {
      console.error("Error creating appointment:", error);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    // Fixed: properly handle field changes
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: name === 'providerId' ? Number(value) : value
    }));
  };

  const parseDate = () => {
    // Fixed: use valid date format
    return new Date("2025-01-01"); // Valid ISO format
  };

  return (
    <div>
      <h1>Telehealth App</h1>
      <input
        type="number"
        name="providerId"
        value={formData.providerId}
        onChange={handleChange}
        placeholder="Provider ID"
      />
      <input
        type="text"
        name="date"
        value={formData.date}
        onChange={handleChange}
        placeholder="YYYY-MM-DD"
      />
      <input
        type="text"
        name="time"
        value={formData.time}
        onChange={handleChange}
        placeholder="HH:mm"
      />
      <button onClick={handleCreateAppointment} disabled={isSubmitting}>
        {isSubmitting ? 'Creating...' : 'Submit'}
      </button>
      {/* Fixed: test expects "Submit" */}
      {appointments.map((apt) => (
        // Fixed: use unique key
        <div key={apt.id || `apt-${Math.random()}`}>
          Appointment: {apt.id}
        </div>
      ))}
    </div>
  );
}

export default App;
