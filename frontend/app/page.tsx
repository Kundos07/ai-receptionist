'use client';

import { useState } from 'react';

type Message = {
  id: number;
  sender: 'customer' | 'ai';
  content: string;
};

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([
    { id: 1, sender: 'ai', content: 'Good morning! Welcome to KlinikCare Medical Centre. How can I help you today?' },
  ]);
  const [input, setInput] = useState('');

  const sendMessage = () => {
    if (!input.trim()) return;

    const newMessage: Message = {
      id: Date.now(),
      sender: 'customer',
      content: input,
    };

    setMessages((prev) => [...prev, newMessage]);
    setInput('');

    // Placeholder AI response — will be replaced with real backend call in Step 7
    setTimeout(() => {
      setMessages((prev) => [
        ...prev,
        { id: Date.now() + 1, sender: 'ai', content: '(AI response will appear here once connected)' },
      ]);
    }, 500);
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      sendMessage();
    }
  };

  return (
    <main style={{ maxWidth: '600px', margin: '2rem auto', fontFamily: 'sans-serif' }}>
      <h1>KlinikCare AI Receptionist</h1>

      <div
        style={{
          border: '1px solid #ccc',
          borderRadius: '8px',
          height: '400px',
          overflowY: 'auto',
          padding: '1rem',
          marginBottom: '1rem',
        }}
      >
        {messages.map((msg) => (
          <div
            key={msg.id}
            style={{
              textAlign: msg.sender === 'customer' ? 'right' : 'left',
              marginBottom: '0.5rem',
            }}
          >
            <span
              style={{
                display: 'inline-block',
                padding: '0.5rem 1rem',
                borderRadius: '12px',
                backgroundColor: msg.sender === 'customer' ? '#DCF8C6' : '#F1F0F0',
                maxWidth: '80%',
              }}
            >
              {msg.content}
            </span>
          </div>
        ))}
      </div>

      <div style={{ display: 'flex', gap: '0.5rem' }}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Type a message..."
          style={{ flex: 1, padding: '0.5rem', borderRadius: '6px', border: '1px solid #ccc' }}
        />
        <button
          onClick={sendMessage}
          style={{ padding: '0.5rem 1rem', borderRadius: '6px', border: 'none', backgroundColor: '#4CAF50', color: 'white' }}
        >
          Send
        </button>
      </div>
    </main>
  );
}