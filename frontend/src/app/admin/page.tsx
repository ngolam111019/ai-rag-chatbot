"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

export default function Admin() {
  const [files, setFiles] = useState<string[]>([]);
  const [token, setToken] = useState("");
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  useEffect(() => {
    const savedToken = localStorage.getItem("admin_token");
    if (!savedToken) {
      router.push("/login");
    } else {
      setToken(savedToken);
      fetchFiles(savedToken);
    }
  }, []);

  const fetchFiles = async (t: string) => {
    try {
        const res = await fetch("http://localhost:8000/api/documents", {
        headers: { Authorization: `Basic ${t}` }
        });
        if (res.status === 401) {
            localStorage.removeItem("admin_token");
            router.push("/login");
            return;
        }
        const data = await res.json();
        if (data.files) setFiles(data.files);
    } catch(err) {
        console.error("Lỗi API get documents");
    }
  };

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    
    setLoading(true);
    try {
        const res = await fetch("http://localhost:8000/api/documents/upload", {
            method: "POST",
            headers: { Authorization: `Basic ${token}` },
            body: formData,
        });
        const data = await res.json();
        alert(data.message || data.detail);
        fetchFiles(token);
    } catch(err) {
        alert("Lỗi upload file");
    }
    setLoading(false);
    e.target.value = ''; // Reset input
  };

  const handleDelete = async (filename: string) => {
    if(!confirm(`Bạn có chắc chắn muốn xóa [${filename}] khỏi Não của AI không?`)) return;
    
    await fetch(`http://localhost:8000/api/documents/${filename}`, {
      method: "DELETE",
      headers: { Authorization: `Basic ${token}` }
    });
    fetchFiles(token);
  };

  const handleLogout = () => {
    localStorage.removeItem("admin_token");
    router.push("/login");
  };

  if (!token) return null;

  return (
    <div className="min-h-screen bg-gray-50 font-sans p-8">
      <div className="max-w-5xl mx-auto">
        
        <div className="flex justify-between items-center mb-8 bg-white p-6 rounded-xl shadow-sm border">
          <div>
            <h1 className="text-3xl font-bold text-gray-800">Kho Dữ Liệu Gara (AutoFix)</h1>
            <p className="text-gray-500 mt-1">Quản lý Service Manuals, Sơ đồ điện, và mã lỗi OBD2</p>
          </div>
          <div className="space-x-4 flex items-center">
              <a href="/" className="text-blue-600 bg-blue-50 px-4 py-2 rounded-lg hover:bg-blue-100 transition font-medium">Về trang Chat</a>
              <button onClick={handleLogout} className="text-red-500 hover:text-red-700 font-medium px-4">Đăng xuất</button>
          </div>
        </div>
        
        <div className="mb-8 p-8 bg-white shadow-sm rounded-xl border border-dashed border-gray-300 text-center">
          <div className="mb-4">
              <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
              </svg>
          </div>
          <h2 className="text-xl font-semibold mb-2">Tải tài liệu Hãng (Service Manual, TSB) lên não AI</h2>
          <p className="text-gray-500 mb-6 text-sm">AI sẽ tự động đọc, cắt nhỏ và mã hóa file này vào Database để thợ xe có thể tra cứu</p>
          
          <label className={`cursor-pointer inline-block bg-blue-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-blue-700 transition ${loading ? 'opacity-50 pointer-events-none' : ''}`}>
             {loading ? 'Đang nhồi vào não AI...' : 'Chọn File Upload'}
             <input type="file" accept=".pdf,.txt" onChange={handleUpload} className="hidden" disabled={loading} />
          </label>
        </div>

        <div className="bg-white shadow-sm rounded-xl border overflow-hidden">
          <table className="min-w-full text-left border-collapse">
            <thead className="bg-gray-50 border-b">
              <tr>
                <th className="p-4 font-semibold text-gray-700">Tên Tài Liệu Đã Học</th>
                <th className="p-4 text-right font-semibold text-gray-700 w-32">Hành động</th>
              </tr>
            </thead>
            <tbody>
              {files.map(f => (
                <tr key={f} className="border-b hover:bg-gray-50 transition">
                  <td className="p-4 text-gray-800 font-medium">{f}</td>
                  <td className="p-4 text-right">
                    <button onClick={() => handleDelete(f)} className="text-red-500 hover:text-red-700 hover:bg-red-50 px-3 py-1 rounded transition">Xóa</button>
                  </td>
                </tr>
              ))}
              {files.length === 0 && (
                  <tr>
                      <td colSpan={2} className="p-8 text-center text-gray-500 italic">Chưa có tài liệu nào trong Database. Hãy upload file để AI bắt đầu học!</td>
                  </tr>
              )}
            </tbody>
          </table>
        </div>

      </div>
    </div>
  );
}
