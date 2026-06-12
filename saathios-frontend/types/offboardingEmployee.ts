export interface OffboardingEmployee {
  id: string;
  role: string;
  user_id?: string;
  user?: {
    name?: string;
    designation?: string;
  } | null;
}