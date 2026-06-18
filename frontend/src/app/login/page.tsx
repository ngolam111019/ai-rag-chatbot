"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";

export default function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const router = useRouter();

  const handleLogin = () => {
    // Encode Basic Auth Base64
    const token = btoa(`${username}:${password}`);
    localStorage.setItem("admin_token", token);
    router.push("/admin");
  };

  return (
    <div className="flex h-screen items-center justify-center bg-gray-100 font-sans">
      <div className="p-8 bg-white rounded-xl shadow-lg w-96 border">
        <div className="text-center mb-8">
            <h1 className="text-2xl font-bold text-gray-800">Quản Trị Gara - AutoFix</h1>
            <p className="text-gray-500 text-sm mt-2">Cập nhật tài liệu sửa chữa cho hệ thống AI</p>
        </div>
        
        <input 
            className="w-full border border-gray-300 rounded-lg p-3 mb-4 focus:ring-2 focus:ring-blue-500 focus:outline-none" 
            placeholder="Tài khoản (admin)" 
            value={username} 
            onChange={e => setUsername(e.target.value)} 
        />
        <input 
            className="w-full border border-gray-300 rounded-lg p-3 mb-6 focus:ring-2 focus:ring-blue-500 focus:outline-none" 
            type="password" 
            placeholder="Mật khẩu (admin123)" 
            value={password} 
            onChange={e => setPassword(e.target.value)} 
            onKeyDown={(e) => e.key === "Enter" && handleLogin()}
        />
        
        <button onClick={handleLogin} className="w-full bg-blue-600 text-white font-medium p-3 rounded-lg hover:bg-blue-700 transition">
            Truy cập
        </button>
      </div>
    </div>
  );
}
