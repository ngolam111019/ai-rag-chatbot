"use client";

import { useState, useRef, useEffect } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export default function Home() {
  const [messages, setMessages] = useState<{ role: "user" | "ai"; text: string }[]>([
    { role: "ai", text: "Chào anh em thợ! AutoFix AI đã sẵn sàng. Anh em cần tra cứu mã lỗi, lực siết, hay sơ đồ điện của dòng xe nào?" }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const sendMessage = async (overrideText?: string) => {
    const textToSend = overrideText || input;
    if (!textToSend.trim()) return;
    
    setMessages((prev) => [...prev, { role: "user", text: textToSend }]);
    if (!overrideText) setInput("");
    setLoading(true);

    try {
      const res = await fetch("http://localhost:8000/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: textToSend }),
      });
      const data = await res.json();
      setMessages((prev) => [...prev, { role: "ai", text: data.answer || data.message }]);
    } catch (err) {
      setMessages((prev) => [...prev, { role: "ai", text: "Lỗi kết nối với máy chủ AI." }]);
    }
    setLoading(false);
  };

  const quickActions = [
    "Tôi cần tra mã lỗi OBD2",
    "Thông số lực siết nắp máy",
    "Sơ đồ mạch điện cảm biến"
  ];

  return (
    <div className="flex flex-col h-screen bg-gray-950 text-gray-200 font-sans">
      {/* Header */}
      <div className="bg-gray-900 border-b border-gray-800 p-4 flex justify-between items-center z-10 shadow-md">
        <div className="flex items-center space-x-2">
          <svg className="w-8 h-8 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" /></svg>
          <h1 className="text-xl font-bold text-white tracking-wide">AutoFix AI</h1>
        </div>
        <a href="/admin" className="text-gray-400 hover:text-white hover:underline text-sm font-medium transition">Quản Trị Gara</a>
      </div>

      {/* Chat Area */}
      <div className="flex-1 overflow-y-auto p-4 md:p-6 space-y-6">
        {messages.map((m, i) => (
          <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
            <div className={`max-w-[85%] md:max-w-[75%] p-4 rounded-2xl shadow-lg overflow-x-auto ${m.role === "user" ? "bg-blue-600 text-white rounded-br-none" : "bg-gray-800 text-gray-200 border border-gray-700 rounded-bl-none"}`}>
              {m.role === "user" ? (
                <div className="text-[1.05rem]">{m.text}</div>
              ) : (
                <div className="prose prose-invert prose-sm md:prose-base max-w-none prose-pre:bg-gray-900 prose-pre:border prose-pre:border-gray-700">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>{m.text}</ReactMarkdown>
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="max-w-[85%] p-4 rounded-2xl bg-gray-800 text-gray-400 italic flex space-x-2 items-center border border-gray-700">
              <span className="w-2 h-2 bg-gray-500 rounded-full animate-bounce"></span>
              <span className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{animationDelay: "0.2s"}}></span>
              <span className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{animationDelay: "0.4s"}}></span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="p-4 bg-gray-900 border-t border-gray-800 shadow-[0_-4px_6px_-1px_rgba(0,0,0,0.3)]">
        <div className="max-w-4xl mx-auto">
          {/* Quick Actions */}
          <div className="flex space-x-2 overflow-x-auto mb-3 pb-1 hide-scrollbar" style={{scrollbarWidth: 'none', msOverflowStyle: 'none'}}>
            {quickActions.map((action, idx) => (
              <button 
                key={idx}
                onClick={() => sendMessage(action)}
                className="whitespace-nowrap bg-gray-800 border border-gray-700 text-gray-300 text-sm px-4 py-2 rounded-full hover:bg-gray-700 hover:text-white transition"
              >
                {action}
              </button>
            ))}
          </div>

          <div className="flex space-x-2">
            <input
              type="text"
              className="flex-1 bg-gray-800 border border-gray-700 text-white rounded-xl px-5 py-3 md:py-4 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 text-[1.05rem]"
              placeholder="Nhập câu hỏi hoặc mã lỗi..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && sendMessage()}
            />
            <button
              onClick={() => sendMessage()}
              disabled={loading}
              className="bg-blue-600 text-white px-6 md:px-8 py-3 md:py-4 rounded-xl hover:bg-blue-700 transition font-bold shadow-lg disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
            >
              Gửi
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
