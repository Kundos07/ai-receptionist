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

const statusStyles: Record<string, string> = {
  CONFIRMED: 'bg-emerald-100 text-emerald-700',
  PENDING: 'bg-amber-100 text-amber-700',
  CANCELLED: 'bg-red-100 text-red-700',
  COMPLETED: 'bg-slate-100 text-slate-600',
  OPEN: 'bg-blue-100 text-blue-700',
  HUMAN_REQUIRED: 'bg-orange-100 text-orange-700',
  CLOSED: 'bg-slate-100 text-slate-600',
};

function StatusBadge({ status }: { status: string }) {
  return (
    <span className={`px-2.5 py-1 rounded-full text-xs font-medium ${statusStyles[status] || 'bg-slate-100 text-slate-600'}`}>
      {status}
    </span>
  );
}

export default function Dashboard() {
  const [overview, setOverview] = useState<Overview | null>(null);
  const [appointments, setAppointments] = useState<Appointment[]>([]);
  const [conversations, setConversations] = useState<Conversation[]>([]);

  useEffect(() => {
    fetch('http://localhost:8000/api/dashboard/overview').then((res) => res.json()).then(setOverview);
    fetch('http://localhost:8000/api/dashboard/appointments').then((res) => res.json()).then(setAppointments);
    fetch('http://localhost:8000/api/dashboard/conversations').then((res) => res.json()).then(setConversations);
  }, []);

  return (
    <main className="min-h-screen bg-slate-50 py-10 px-4">
      <div className="max-w-5xl mx-auto space-y-8">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">KlinikCare Staff Dashboard</h1>
          <p className="text-slate-500 text-sm mt-1">Live view of bookings and customer conversations</p>
        </div>

        {/* Overview */}
        <section>
          <h2 className="text-sm font-semibold text-slate-500 uppercase tracking-wide mb-3">Overview</h2>
          {overview ? (
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <Card label="Total Customers" value={overview.total_customers} />
              <Card label="Total Appointments" value={overview.total_appointments} />
              <Card label="Upcoming Appointments" value={overview.upcoming_appointments} accent="text-emerald-600" />
              <Card
                label="Needs Human Attention"
                value={overview.conversations_needing_attention}
                accent={overview.conversations_needing_attention > 0 ? 'text-orange-600' : undefined}
              />
            </div>
          ) : (
            <p className="text-slate-400 text-sm">Loading...</p>
          )}
        </section>

        {/* Appointments */}
        <section className="bg-white rounded-2xl border border-slate-200 overflow-hidden">
          <h2 className="text-sm font-semibold text-slate-700 px-5 py-3 border-b border-slate-200">Appointments</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-slate-500 text-xs uppercase tracking-wide">
                  <th className="px-5 py-2 font-medium">Customer</th>
                  <th className="px-5 py-2 font-medium">Service</th>
                  <th className="px-5 py-2 font-medium">Date</th>
                  <th className="px-5 py-2 font-medium">Time</th>
                  <th className="px-5 py-2 font-medium">Status</th>
                </tr>
              </thead>
              <tbody>
                {appointments.map((a) => (
                  <tr key={a.id} className="border-t border-slate-100 hover:bg-slate-50">
                    <td className="px-5 py-3 text-slate-800">{a.customer_name}</td>
                    <td className="px-5 py-3 text-slate-600">{a.service_name}</td>
                    <td className="px-5 py-3 text-slate-600">{a.appointment_date}</td>
                    <td className="px-5 py-3 text-slate-600">{a.appointment_time}</td>
                    <td className="px-5 py-3"><StatusBadge status={a.status} /></td>
                  </tr>
                ))}
                {appointments.length === 0 && (
                  <tr><td colSpan={5} className="px-5 py-6 text-center text-slate-400">No appointments yet</td></tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        {/* Conversations */}
        <section className="bg-white rounded-2xl border border-slate-200 overflow-hidden">
          <h2 className="text-sm font-semibold text-slate-700 px-5 py-3 border-b border-slate-200">Conversations</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-slate-500 text-xs uppercase tracking-wide">
                  <th className="px-5 py-2 font-medium">Customer</th>
                  <th className="px-5 py-2 font-medium">Last Message</th>
                  <th className="px-5 py-2 font-medium">Status</th>
                  <th className="px-5 py-2 font-medium">Updated</th>
                </tr>
              </thead>
              <tbody>
                {conversations.map((c) => (
                  <tr key={c.id} className="border-t border-slate-100 hover:bg-slate-50">
                    <td className="px-5 py-3 text-slate-800">{c.customer_name || 'Unknown'}</td>
                    <td className="px-5 py-3 text-slate-600 max-w-xs truncate">{c.last_message}</td>
                    <td className="px-5 py-3"><StatusBadge status={c.status} /></td>
                    <td className="px-5 py-3 text-slate-500 whitespace-nowrap">
                      {new Date(c.updated_at).toLocaleString()}
                    </td>
                  </tr>
                ))}
                {conversations.length === 0 && (
                  <tr><td colSpan={4} className="px-5 py-6 text-center text-slate-400">No conversations yet</td></tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </main>
  );
}

function Card({ label, value, accent }: { label: string; value: number; accent?: string }) {
  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-4">
      <div className="text-xs text-slate-500">{label}</div>
      <div className={`text-2xl font-semibold mt-1 ${accent || 'text-slate-900'}`}>{value}</div>
    </div>
  );
}