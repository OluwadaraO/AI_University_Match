export type Region =
  | "Northeast"
  | "South"
  | "Midwest"
  | "West";

export type ScholarshipPreference =
  | "full"
  | "partial"
  | "preferred"
  | "none"
  | "unsure";

export type ScholarshipType =
  | "merit"
  | "need"
  | "external";

export interface StudentPreferences {
  intended_majors: string[];
  preferred_regions: Region[];
  annual_tuition_budget: number | null;
  scholarship_preference: ScholarshipPreference;
  scholarship_types: ScholarshipType[];
}

export interface StudentPreferenceResponse
  extends StudentPreferences {
  id: number;
  student_id: number;
}