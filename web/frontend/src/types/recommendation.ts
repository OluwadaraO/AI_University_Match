export type AssessmentStatus =
  | "SATISFIED"
  | "NOT_SATISFIED"
  | "UNKNOWN";

export type AdmissionSource = {
  id: number;
  title: string;
  url: string;
  verified_date: string;
  evidence_text: string | null;
  admission_cycle: string | null;
};

export interface SearchPreferencesSnapshot {
  intended_majors: string[];
  preferred_regions: string[];
  annual_tuition_budget: number | null;
  scholarship_preference: string;
  scholarship_types: string[];
}

export type DiscoveredSource = {
  title: string;
  url: string;
  evidence_text: string;
  retrieved_date: string;
};

export type DiscoveredRequirement = {
  requirement_type: string;
  scope: string;
  description: string;
  source: DiscoveredSource;
  subject: string | null;
  student_grade: string | null;
  minimum_grade: string | null;
  required_value: number | null;
  student_value: number | null;
  status: "SATISFIED" | "NOT_SATISFIED" | "UNKNOWN";
  reason: string;
};

export type SubjectAssessment = {
  requirement_id: number;
  subject_requirement_id: number;
  subject: string;
  requirement_level: string;
  student_grade: string | null;
  minimum_grade: string | null;
  minimum_years: number | null;
  minimum_course_level: string | null;
  status: AssessmentStatus;
  reason: string;
  sources: AdmissionSource[];
};

export type AggregateAssessment = {
  requirement_id: number;
  requirement_type: string;
  requirement_level: string;
  required_value: number | null;
  student_value: number | null;
  minimum_grade: string | null;
  gpa_scale: number | null;
  status: AssessmentStatus;
  reason: string;
  sources: AdmissionSource[];
};

export type UniversityFit = {
  major_match: boolean | null;
  region_match: boolean | null;
  matched_preferences: number;
  evaluated_preferences: number;
  fit_score: number | null;
  explanation: string;
};

export type FinancialSource = {
  title: string;
  url: string;
  verified_date: string | null;
  retrieved_date: string | null;
  evidence_text: string;
  academic_year: string;
  source_origin: "database" | "discovery";
};

export type ScholarshipAssessment = {
  scholarship_id: number | null;
  name: string;
  scholarship_type: string;
  coverage_type: string;
  annual_amount: number | null;
  international_eligible: boolean | null;
  eligibility_status: AssessmentStatus;
  eligibility_requirements: string;
  application_required: boolean | null;
  renewable: boolean | null;
  application_deadline: string | null;
  matches_preference: boolean | null;
  explanation: string;
  source: FinancialSource;
  source_origin: "database" | "discovery";
};

export type FinancialAid = {
  annual_tuition: number | null;

  published_tuition: number | null;

  published_tuition_period:
    | "annual"
    | "semester"
    | "unknown"
    | null;

  published_tuition_applicability:
    | "international"
    | "nonresident"
    | "general_undergraduate"
    | "unknown"
    | null;

  annual_budget: number | null;
  currency: string;
  academic_year: string | null;

  affordability_status:
    | "WITHIN_BUDGET"
    | "ABOVE_BUDGET"
    | "UNKNOWN";

  funding_gap: number | null;
  scholarship_preference: string;

  scholarships: ScholarshipAssessment[];
  tuition_source: FinancialSource | null;

  explanation: string;
  ai_generated: boolean;
  ai_assessment: string | null;
  disclaimer: string;
};

export type ProgramRecommendation = {
  university_id: number | null;
  university_name: string;
  university_country: string;
  program_id: number | null;
  program_name: string;

  university_state: string | null;
  university_region: string | null;

  academic_status: AssessmentStatus;
  evaluated_requirements_status: AssessmentStatus;

  explanation: string;
  subject_assessments: SubjectAssessment[];
  aggregate_assessments: AggregateAssessment[];

  university_fit: UniversityFit | null;
  financial_aid: FinancialAid | null;

  executed_agents: string[];
  requirements_complete: boolean;

  ai_generated: boolean;
  ai_verified: boolean;
  ai_assessment: string | null;
  ai_revisions: number;

  recommendation_origin: "database" | "discovery";

  matched_major: string | null;
  program_source: DiscoveredSource | null;

  discovered_requirements: DiscoveredRequirement[];
  discovered_financial_sources: DiscoveredSource[];

  disclaimer: string;
};

export type RecommendationResponse = {
  student_index: string;
  student_country: string;
  credential_type: string;
  total_recommendations: number;
  discovery_warning: string | null;
  preferences_snapshot: SearchPreferencesSnapshot;
  recommendations: ProgramRecommendation[];
};