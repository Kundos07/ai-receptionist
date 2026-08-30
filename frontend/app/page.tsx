'use client';

import { useState } from 'react';

type Message = {
  id: number;
  sender: 'customer' | 'ai';
  content: string;
};

export default function Home() {
  function getGreeting() {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good morning';
    if (hour < 17) return 'Good afternoon';
    return 'Good evening';
  }

  const [messages, setMessages] = useState<Message[]>([
    { id: 1, sender: 'ai', content: `${getGreeting()}! Welcome to KlinikCare Medical Centre. How can I help you today?` },
  ]);
  const [input, setInput] = useState('');
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMessage: Message = { id: Date.now(), sender: 'customer', content: input };
    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
          const res = await fetch('https://receptionistaiagent-production.up.railway.app/api/chat', {        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: userMessage.content,
          conversation_id: conversationId,
        }),
      });
      const data = await res.json();
      setConversationId(data.conversation_id);
      setMessages((prev) => [...prev, { id: Date.now() + 1, sender: 'ai', content: data.reply }]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { id: Date.now() + 1, sender: 'ai', content: "I'm having trouble connecting right now. Please try again." },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') sendMessage();
  };

  return (
    <main className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
      <div className="w-full max-w-lg bg-white rounded-2xl shadow-sm border border-slate-200 flex flex-col h-[600px]">
        {/* Header */}
        <div className="px-5 py-4 border-b border-slate-200 rounded-t-2xl bg-emerald-600">
          <h1 className="text-white font-semibold text-lg">KlinikCare AI Receptionist</h1>
          <p className="text-emerald-100 text-xs mt-0.5">We typically reply instantly</p>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-4 py-4 space-y-3">
          {messages.map((msg) => (
            <div key={msg.id} className={`flex ${msg.sender === 'customer' ? 'justify-end' : 'justify-start'}`}>
              <div
                className={`max-w-[80%] px-4 py-2 rounded-2xl text-sm leading-relaxed whitespace-pre-wrap ${
                  msg.sender === 'customer'
                    ? 'bg-emerald-600 text-white rounded-br-sm'
                    : 'bg-slate-100 text-slate-800 rounded-bl-sm'
                }`}
              >
                {msg.content}
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex justify-start">
              <div className="bg-slate-100 text-slate-400 px-4 py-2 rounded-2xl rounded-bl-sm text-sm">
                Typing...
              </div>
            </div>
          )}
        </div>

        {/* Input */}
        <div className="p-3 border-t border-slate-200 flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Type a message..."
            disabled={loading}
            className="flex-1 px-4 py-2 rounded-full border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500 disabled:opacity-50"
          />
          <button
            onClick={sendMessage}
            disabled={loading}
            className="px-5 py-2 bg-emerald-600 text-white text-sm font-medium rounded-full hover:bg-emerald-700 disabled:opacity-50 transition-colors"
          >
            Send
          </button>
        </div>
      </div>
    </main>
  );
}