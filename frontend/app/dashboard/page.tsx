'use client';

import { useEffect, useState } from 'react';

type Overview = {
  total_customers: number;
  total_appointments: number;
  upcoming_appointments: number;
  conversations_needing_attention: number;
};

type Appointment = {
  id: string;
  customer_name: string;
  service_name: string;
  appointment_date: string;
  appointment_time: string;
  status: string;
};

type Conversation = {
  id: string;
  customer_name: string | null;
  last_message: string | null;
  status: string;
  updated_at: string;
};

export default function Dashboard() {
  const [overview, setOverview] = useState<Overview | null>(null);
  const [appointments, setAppointments] = useState<Appointment[]>([]);
  const [conversations, setConversations] = useState<Conversation[]>([]);

  useEffect(() => {
    fetch('http://localhost:8000/api/dashboard/overview')
      .then((res) => res.json())
      .then(setOverview);

    fetch('http://localhost:8000/api/dashboard/appointments')
      .then((res) => res.json())
      .then(setAppointments);

    fetch('http://localhost:8000/api/dashboard/conversations')
      .then((res) => res.json())
      .then(setConversations);
  }, []);

  return (
    <main style={{ maxWidth: '900px', margin: '2rem auto', fontFamily: 'sans-serif', padding: '0 1rem' }}>
      <h1>KlinikCare Staff Dashboard</h1>

      {/* Overview */}
      <section style={{ marginBottom: '2rem' }}>
        <h2>Overview</h2>
        {overview ? (
          <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
            <Card label="Total Customers" value={overview.total_customers} />
            <Card label="Total Appointments" value={overview.total_appointments} />
            <Card label="Upcoming Appointments" value={overview.upcoming_appointments} />
            <Card label="Needs Human Attention" value={overview.conversations_needing_attention} />
          </div>
        ) : (
          <p>Loading...</p>
        )}
      </section>

      {/* Appointments */}
      <section style={{ marginBottom: '2rem' }}>
        <h2>Appointments</h2>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '2px solid #ccc', textAlign: 'left' }}>
              <th style={{ padding: '0.5rem' }}>Customer</th>
              <th style={{ padding: '0.5rem' }}>Service</th>
              <th style={{ padding: '0.5rem' }}>Date</th>
              <th style={{ padding: '0.5rem' }}>Time</th>
              <th style={{ padding: '0.5rem' }}>Status</th>
            </tr>
          </thead>
          <tbody>
            {appointments.map((a) => (
              <tr key={a.id} style={{ borderBottom: '1px solid #eee' }}>
                <td style={{ padding: '0.5rem' }}>{a.customer_name}</td>
                <td style={{ padding: '0.5rem' }}>{a.service_name}</td>
                <td style={{ padding: '0.5rem' }}>{a.appointment_date}</td>
                <td style={{ padding: '0.5rem' }}>{a.appointment_time}</td>
                <td style={{ padding: '0.5rem' }}>{a.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {/* Conversations */}
      <section>
        <h2>Conversations</h2>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '2px solid #ccc', textAlign: 'left' }}>
              <th style={{ padding: '0.5rem' }}>Customer</th>
              <th style={{ padding: '0.5rem' }}>Last Message</th>
              <th style={{ padding: '0.5rem' }}>Status</th>
              <th style={{ padding: '0.5rem' }}>Updated</th>
            </tr>
          </thead>
          <tbody>
            {conversations.map((c) => (
              <tr key={c.id} style={{ borderBottom: '1px solid #eee' }}>
                <td style={{ padding: '0.5rem' }}>{c.customer_name || 'Unknown'}</td>
                <td style={{ padding: '0.5rem', maxWidth: '400px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                  {c.last_message}
                </td>
                <td style={{ padding: '0.5rem' }}>{c.status}</td>
                <td style={{ padding: '0.5rem' }}>{new Date(c.updated_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </main>
  );
}

function Card({ label, value }: { label: string; value: number }) {
  return (
    <div style={{ border: '1px solid #ccc', borderRadius: '8px', padding: '1rem', minWidth: '150px' }}>
      <div style={{ fontSize: '0.85rem', color: '#666' }}>{label}</div>
      <div style={{ fontSize: '1.8rem', fontWeight: 'bold' }}>{value}</div>
    </div>
  );
}