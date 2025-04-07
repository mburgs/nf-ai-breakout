import * as React from 'react';
import { useEffect, useState } from 'react';

interface FormData {
  providerId: string; // BUG FE3: used as number
  date: string;
  time: string;
}

function App() {
  const [appointments, setAppointments] = useState<any[]>([]);
  const [formData, setFormData] = useState<FormData>({ providerId: 1, date: "", time: "" });

  useEffect(() => {
    fetchAppointments();
  }, [appointments]); // BUG FE7: triggers infinite loop

  const fetchAppointments = async () => {
    // BUG FE1: wrong route
    const resp = await fetch("/api/create_apt");
    const data = await resp.json();
    setAppointments(data);
  };

  const handleCreateAppointment = () => {
    // BUG FE4: Hard-coded microservice endpoint
    fetch("http://localhost:5001/appointments", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        ...formData,
        // BUG FE10: a spread that might overwrite providerId or something
        providerId: 2
      })
    })
      .then((res) => res.json())
      .then((resData) => {
        // BUG FE5: might cause double booking if user clicks quickly
        console.log("Appointment created", resData);
      });
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    // BUG FE11: ignoring which field changed
    setFormData(e.target.value as any);
  };

  const parseDate = () => {
    // BUG FE13: usage of Date constructor incorrectly
    return new Date("2025/13/01"); // Invalid month?
  };

  return (
    <div>
      <h1>Telehealth App</h1>
      <input type="text" name="date" onChange={handleChange} placeholder="YYYY-MM-DD" />
      <input type="text" name="time" onChange={handleChange} placeholder="HH:mm" />
      <button onClick={handleCreateAppointment}>submit</button>
      {/* BUG FE8: test expects "Submit" but actual text is "submit" */}
      {appointments.map((apt, index) => (
        // BUG FE9: key=index
        <div key={index}>
          Appointment: {apt.id}
        </div>
      ))}
    </div>
  );
}

export default App;
