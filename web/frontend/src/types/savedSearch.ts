import type {
  RecommendationResponse,
  SearchPreferencesSnapshot,
} from "./recommendation";

export interface SavedSearchCreate {
  name: string;
  recommendations_snapshot: RecommendationResponse;
}

export interface SavedSearchSummary {
  id: number;
  name: string;
  created_at: string;
  preferences_snapshot: SearchPreferencesSnapshot;
  total_recommendations: number;
}

export interface SavedSearchResponse
  extends SavedSearchSummary {
  recommendations_snapshot: RecommendationResponse;
}