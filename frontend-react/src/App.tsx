import * as React from 'react';
import { useEffect, useState } from 'react';

interface FormData {
  providerId: number;
  date: string;
  time: string;
}

function App() {
  const [appointments, setAppointments] = useState<any[]>([]);
  const [formData, setFormData] = useState<FormData>({ providerId: 1, date: "", time: "" });

  useEffect(() => {
    fetchAppointments();
  }, []);

  const fetchAppointments = async () => {
    const resp = await fetch("/appointments");
    const data = await resp.json();
    setAppointments(data);
  };

  const handleCreateAppointment = () => {
    fetch("/appointments", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        ...formData
      })
    })
      .then((res) => res.json())
      .then((resData) => {
        console.log("Appointment created", resData);
      });
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const parseDate = () => {
    return new Date("2025-01-13");
  };

  return (
    <div>
      <h1>Telehealth App</h1>
      <input type="text" name="date" onChange={handleChange} placeholder="YYYY-MM-DD" />
      <input type="text" name="time" onChange={handleChange} placeholder="HH:mm" />
      <button onClick={handleCreateAppointment}>Submit</button>
      {appointments.map((apt, index) => (
        <div key={apt.id || index}>
          Appointment: {apt.id}
        </div>
      ))}
    </div>
  );
}

export default App;
