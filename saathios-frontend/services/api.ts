// services/api.ts
const BASE_URL = "http://localhost:8000";

function getAuthHeaders(): HeadersInit {
  if (typeof window !== "undefined") {
    const activeUserId = localStorage.getItem("current_user_id") || "c8b09b9f-8677-43f2-bd98-e6039b0846de"; // Fallback: Default HR
    return {
      "Content-Type": "application/json",
      "X-User-Id": activeUserId,
    };
  }
  return { "Content-Type": "application/json" };
}

export async function getCandidates() {
  const res = await fetch(`${BASE_URL}/recruitment/candidates`, { headers: getAuthHeaders() });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getCandidateInsights(candidateId: string) {
  const res = await fetch(`${BASE_URL}/recruitment/candidate/${candidateId}`, { headers: getAuthHeaders() });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getEmployees() {
  const res = await fetch(`${BASE_URL}/performance/employees`, { headers: getAuthHeaders() });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getPerformanceReview(name: string) {
  const res = await fetch(`${BASE_URL}/performance/review/${encodeURIComponent(name)}`, { headers: getAuthHeaders() });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getOnboardingEmployees() {
  const res = await fetch(`${BASE_URL}/onboarding/employees`, { headers: getAuthHeaders() });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getOnboardingByEmployee(id: string) {
  const res = await fetch(`${BASE_URL}/onboarding/employee/${id}`, { headers: getAuthHeaders() });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}



export async function getOffboardingEmployees() {
  const res = await fetch(`${BASE_URL}/offboarding/employees`, { headers: getAuthHeaders() });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getOffboarding(id: string) {
  const res = await fetch(`${BASE_URL}/offboarding/${id}`, { headers: getAuthHeaders() });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getDashboard() {

  const response =
    await fetch(
      "http://localhost:8000/dashboard"
    );

  return response.json();
}

export async function getSystemUsers() {
  const res = await fetch("http://localhost:8000/system/users");
  if (!res.ok) throw new Error("Failed to load live system users");
  return res.json();
}
