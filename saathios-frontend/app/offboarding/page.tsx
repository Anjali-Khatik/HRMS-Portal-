"use client";
import { useEffect, useState } from "react";
import { getOffboarding, getOffboardingEmployees } from "@/services/api";
import { OffboardingTask } from "@/types/offboarding";
import { OffboardingEmployee } from "@/types/offboardingEmployee";

export default function OffboardingPage() {
  const [employees, setEmployees] = useState<OffboardingEmployee[]>([]);
  const [selectedEmployee, setSelectedEmployee] = useState<OffboardingEmployee | null>(null);
  const [tasks, setTasks] = useState<OffboardingTask[]>([]);
  const [loading, setLoading] = useState(false);
  const [accessError, setAccessError] = useState<string | null>(null);

  useEffect(() => {
    async function loadEmployees() {
      try {
        const data = await getOffboardingEmployees();
        setEmployees(data);
        if (data.length > 0) setSelectedEmployee(data[0]);
      } catch (error) {
        setAccessError("🔒 Security Restriction: Offboarding operational records are restricted for your role profile.");
      }
    }
    loadEmployees();
  }, []);

  useEffect(() => {
    async function loadTasks() {
      if (!selectedEmployee?.id) return;
      setLoading(true);
      try {
        const data = await getOffboarding(selectedEmployee.id);
        setTasks(data);
      } catch (error) {
        console.error(error);
      } finally { setLoading(false); }
    }
    loadTasks();
  }, [selectedEmployee]);

  const completed = tasks.filter(t => t.status === "COMPLETED").length;
  const pending = tasks.filter(t => t.status === "PENDING").length;
  const inProgress = tasks.filter(t => t.status === "IN_PROGRESS").length;
  const accessRevocations = tasks.filter(t => t.category === "ACCESS").length;
  const progress = tasks.length ? Math.round((completed / tasks.length) * 100) : 0;

  if (accessError) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center p-8">
        <div className="bg-white p-8 rounded-2xl shadow-xl max-w-md text-center border border-red-200">
          <div className="text-4xl mb-4">⛔</div>
          <h2 className="text-xl font-bold text-slate-900 mb-2">Access Denied</h2>
          <p className="text-slate-600">{accessError}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-red-50 p-8">
      <h1 className="text-4xl font-bold text-red-900 mb-2">👋 Offboarding Intelligence</h1>
      <p className="text-slate-600 mb-8">AI-Powered Employee Exit Journey</p>
      <div className="grid grid-cols-3 gap-6">
        <div className="space-y-3">
          <h2 className="font-bold text-lg">Employees ({employees.length})</h2>
          {employees.map(emp => (
            <div
              key={emp.id}
              onClick={() => setSelectedEmployee(emp)}
              className={`p-4 rounded-xl cursor-pointer border ${selectedEmployee?.id === emp.id ? "bg-red-100 border-red-500" : "bg-white"}`}
            >
              <div className="font-semibold">{emp.users?.name ?? "Unknown User"}</div>
              <div className="text-sm text-slate-500">{emp.users?.designation ?? "N/A"}</div>
            </div>
          ))}
        </div>
        <div className="col-span-2 space-y-6">
          {loading && <div className="bg-white p-6 rounded-2xl shadow">Loading Offboarding Data...</div>}
          {!loading && selectedEmployee && (
            <>
              <div className="bg-white rounded-2xl p-6 shadow">
                <h2 className="font-semibold mb-3">Offboarding Progress</h2>
                <div className="w-full bg-slate-200 h-4 rounded-full">
                  <div className="bg-red-500 h-4 rounded-full" style={{ width: `${progress}%` }} />
                </div>
                <p className="mt-3">{progress}% Complete</p>
              </div>
              <div className="grid grid-cols-4 gap-4">
                <div className="bg-white p-5 rounded-2xl shadow"><h3>Total</h3><p className="text-3xl font-bold">{tasks.length}</p></div>
                <div className="bg-white p-5 rounded-2xl shadow"><h3>Completed</h3><p className="text-3xl font-bold text-green-600">{completed}</p></div>
                <div className="bg-white p-5 rounded-2xl shadow"><h3>Pending</h3><p className="text-3xl font-bold text-orange-600">{pending}</p></div>
                <div className="bg-white p-5 rounded-2xl shadow"><h3>In Progress</h3><p className="text-3xl font-bold text-blue-600">{inProgress}</p></div>
              </div>
              <div className="bg-white p-6 rounded-2xl shadow">
                <h3 className="font-semibold mb-2">AI Recommendation</h3>
                <p>{pending > 0 ? `Complete ${pending} pending tasks before final exit.` : "All offboarding tasks are completed."}</p>
              </div>
              <div className="bg-white rounded-2xl p-5 shadow">
                <h3>Access Tasks</h3>
                <p className="text-3xl font-bold text-red-600">{accessRevocations}</p>
              </div>
              <div className="bg-white p-6 rounded-2xl shadow">
                <h3 className="font-semibold mb-4">Tasks</h3>
                <div className="space-y-4">
                  {tasks.map(task => (
                    <div key={task.id} className="flex justify-between border-b pb-3">
                      <div>
                        <div>{task.task_name}</div>
                        <div className="text-xs text-slate-500">{task.category}</div>
                      </div>
                      <div>{task.status === "COMPLETED" ? "✅" : task.status === "IN_PROGRESS" ? "⏳" : "⌛"}</div>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}