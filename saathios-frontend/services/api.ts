const API_URL = "http://localhost:8000";

export async function getCandidates() {
  const response = await fetch(
    `${API_URL}/recruitment/candidates`
  );

  return response.json();
}

export async function getCandidateInsights(
  candidateId: string
) {

  const response = await fetch(
    `http://localhost:8000/recruitment/candidate/${candidateId}`
  );

  return response.json();
}

export async function getDashboard() {

  const response =
    await fetch(
      "http://localhost:8000/dashboard"
    );

  return response.json();
}

export async function getPerformance(
  employeeId: string
) {

  const response = await fetch(
    `http://localhost:8000/performance/${employeeId}`
  );

  return response.json();
}

export async function getOnboarding(
  employeeId: string
) {

  const response = await fetch(
    `http://localhost:8000/onboarding/${employeeId}`
  );

  return response.json();
}



export async function getEmployees() {

  const response = await fetch(
    "http://localhost:8000/performance/employees"
  );

  return response.json();
}

export async function getPerformanceReview(
  employeeName: string
) {

  const response = await fetch(
    `http://localhost:8000/performance/review/${employeeName}`
  );

  return response.json();
}

export async function getPerformanceDashboard() {

  const response = await fetch(
    "http://localhost:8000/performance/dashboard"
  );

  return response.json();
}

export async function getOnboardingEmployees() {

  const response = await fetch(
    "http://localhost:8000/onboarding/employees"
  );

  return response.json();
}



export async function getOnboardingByEmployee(
  employeeId: string
) {

  const response = await fetch(
    `http://localhost:8000/onboarding/employee/${employeeId}`
  );

  return response.json();
}
export async function getOffboardingEmployees() {
  try {
    const response = await fetch(
      "http://localhost:8000/offboarding/employees"
    );

    const data = await response.json();
    return Array.isArray(data) ? data : [];
  } catch (err) {
    console.error("API error (employees):", err);
    return [];
  }
}

export async function getOffboarding(employeeId: string) {
  try {
    const response = await fetch(
      `http://localhost:8000/offboarding/${employeeId}`
    );

    const data = await response.json();
    return Array.isArray(data) ? data : [];
  } catch (err) {
    console.error("API error (tasks):", err);
    return [];
  }
}