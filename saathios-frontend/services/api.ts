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