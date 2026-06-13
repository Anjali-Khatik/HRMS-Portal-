// types/offboardingEmployee.ts
export interface OffboardingEmployee {
  id: string;
  status: string; // added to help tracking
  role: string | null;
  users: {        // Changed from 'user' to 'users' to match backend
    name: string;
    designation: string;
  } | null;       // Handled nullable state
}