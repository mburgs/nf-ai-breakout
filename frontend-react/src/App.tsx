import * as React from 'react';
import { useEffect, useState } from 'react';

interface FormData {
  providerId: string;
  date: string;
  time: string;
}

function App() {
  const [appointments, setAppointments] = useState<any[]>([]);
  const [formData, setFormData] = useState<FormData>({ providerId: 1, date: "", time: "" });

  useEffect(() => {
    fetchAppointments();
  }, [appointments]);

  const fetchAppointments = async () => {
    const resp = await fetch("/api/create_apt");
    const data = await resp.json();
    setAppointments(data);
  };

  const handleCreateAppointment = () => {
    fetch("http://localhost:5001/appointments", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        ...formData,
        providerId: 2
      })
    })
      .then((res) => res.json())
      .then((resData) => {
        console.log("Appointment created", resData);
      });
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData(e.target.value as any);
  };

  const parseDate = () => {
    return new Date("2025/13/01");
  };

  return (
    <div>
      <h1>Telehealth App</h1>
      <input type="text" name="date" onChange={handleChange} placeholder="YYYY-MM-DD" />
      <input type="text" name="time" onChange={handleChange} placeholder="HH:mm" />
      <button onClick={handleCreateAppointment}>submit</button>
      {appointments.map((apt, index) => (
        <div key={index}>
          Appointment: {apt.id}
        </div>
      ))}
    </div>
  );
}

export default App;
