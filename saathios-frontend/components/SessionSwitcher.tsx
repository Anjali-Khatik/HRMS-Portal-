// components/SessionSwitcher.tsx
"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getSystemUsers } from "@/services/api";

interface DBUser {
  id: string;
  name: string;
  role: string;
  designation: string;
}

export default function SessionSwitcher() {
  const router = useRouter();
  const [users, setUsers] = useState<DBUser[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadUsers() {
      try {
        const data = await getSystemUsers();
        setUsers(data);
        
        // If no user session is active yet, automatically pick the first real user
        if (typeof window !== "undefined" && !localStorage.getItem("current_user_id") && data.length > 0) {
          localStorage.setItem("current_user_id", data[0].id);
        }
      } catch (error) {
        console.error("Error loading system users:", error);
      } finally {
        setLoading(false);
      }
    }
    loadUsers();
  }, []);

  const handleUserChange = (userId: string) => {
    localStorage.setItem("current_user_id", userId);
    router.refresh(); 
    window.location.reload(); // Refresh the browser context to apply new headers
  };

  if (loading) {
    return <div className="bg-slate-900 text-white p-4 text-xs">Syncing with live user profiles...</div>;
  }

  return (
    <div className="bg-slate-900 text-white p-4 flex justify-between items-center text-sm shadow-md">
      <div>
        <strong>🔑 Live RBAC Identity Selector:</strong> Acting as a profile from your live database tables.
      </div>
      <select 
        className="bg-slate-800 text-white border border-slate-700 px-3 py-1.5 rounded focus:outline-none focus:ring-2 focus:ring-sky-500"
        onChange={(e) => handleUserChange(e.target.value)}
        defaultValue={typeof window !== "undefined" ? localStorage.getItem("current_user_id") || "" : ""}
      >
        {users.map(user => (
          <option key={user.id} value={user.id}>
            {user.name} ({user.designation || user.role}) — [{user.role}]
          </option>
        ))}
      </select>
    </div>
  );
}