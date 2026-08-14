'use client';

import { useEffect, useState } from 'react';

export default function Home() {
  const [health, setHealth] = useState<string>('Loading...');

  useEffect(() => {
    fetch('http://localhost:8000/health')
      .then((res) => res.json())
      .then((data) => setHealth(JSON.stringify(data)))
      .catch((err) => setHealth('Error: ' + err.message));
  }, []);

  return (
    <main style={{ padding: '2rem', fontFamily: 'sans-serif' }}>
      <h1>AI Receptionist</h1>
      <p>Backend health check: {health}</p>
    </main>
  );
}