import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import {
  ArrowLeft,
  GraduationCap,
  LoaderCircle,
  AlertCircle,
  CalendarDays,
  Bookmark,
  Info,
} from "lucide-react";

import { getSavedSearch } from "../services/api";

import UniversityCard from "../components/recommendations/UniversityCard";

import type {
  SavedSearchResponse,
} from "../types/savedSearch";

export default function SavedSearchDetails() {
  const { searchId } = useParams<{ searchId: string }>();

  const [search, setSearch] = useState<SavedSearchResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadSearch() {
      setLoading(true);
      setError("");
      setSearch(null);

      const id = Number(searchId);

      if (!Number.isSafeInteger(id) || id <= 0) {
        setError("Invalid saved search ID.");
        setLoading(false);
        return;
      }

      try {
        const response = await getSavedSearch(id);

        if (active) {
          setSearch(response);
        }
      } catch (err) {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to retrieve this saved search."
          );
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    loadSearch();

    return () => {
      active = false;
    };
  }, [searchId]);

  function formatBudget(value: number | null) {
    if (value === null) return "Not specified";

    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      maximumFractionDigits: 0,
    }).format(value);
  }

  return (
    <div className="min-h-screen bg-[#FAFAF7]">
      <header className="border-b border-gray-200 bg-white px-6 py-5">
        <div className="mx-auto flex max-w-6xl items-center justify-between">
          <Link
            to="/home"
            className="flex items-center gap-2 font-semibold text-[#123D35]"
          >
            <GraduationCap size={25} />
            AI University Match
          </Link>

          <Link
            to="/profile"
            className="text-sm font-medium text-gray-600 hover:text-emerald-700"
          >
            My Profile
          </Link>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-10">
        <Link
          to="/saved-searches"
          className="mb-8 inline-flex items-center gap-2 text-sm text-gray-500 hover:text-emerald-700"
        >
          <ArrowLeft size={16} />
          Back to saved searches
        </Link>

        {loading && (
          <div role="status" className="py-20 text-center">
            <LoaderCircle
              size={34}
              className="mx-auto animate-spin text-emerald-700"
            />

            <p className="mt-4 text-sm text-gray-500">
              Loading your saved recommendations...
            </p>
          </div>
        )}

        {error && (
          <div
            role="alert"
            className="rounded-xl border border-red-200 bg-red-50 p-5 text-sm text-red-700"
          >
            <div className="flex items-center gap-2">
              <AlertCircle size={19} />
              {error}
            </div>

            <Link
              to="/saved-searches"
              className="mt-4 inline-block font-medium underline"
            >
              Return to saved searches
            </Link>
          </div>
        )}

        {search && !loading && (
          <>
            <div className="mb-8">
              <div className="mb-3 flex items-center gap-2 text-sm font-semibold tracking-wide text-emerald-700">
                <Bookmark size={17} />
                SAVED UNIVERSITY SEARCH
              </div>

              <h1 className="break-words text-4xl font-semibold tracking-tight text-[#172B26]">
                {search.name}
              </h1>

              <div className="mt-4 flex items-center gap-2 text-sm text-gray-500">
                <CalendarDays size={16} />

                Saved{" "}
                {new Date(search.created_at).toLocaleDateString(
                  "en-US",
                  {
                    month: "long",
                    day: "numeric",
                    year: "numeric",
                  }
                )}
              </div>
            </div>

            {/* Historical information notice */}
            <div className="mb-8 flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4">
              <Info
                size={20}
                className="mt-0.5 shrink-0 text-amber-700"
              />

              <div>
                <p className="text-sm font-semibold text-amber-900">
                  These are your previously saved results
                </p>

                <p className="mt-1 text-sm leading-6 text-amber-800">
                  Admission requirements, tuition costs and
                  scholarship opportunities may have changed
                  since this search was saved. Your current
                  preferences do not affect these historical
                  recommendations.
                </p>
              </div>
            </div>

            {/* Original preferences */}
            <section className="mb-10 rounded-2xl border border-gray-200 bg-white p-6">
              <h2 className="text-lg font-semibold text-[#172B26]">
                Original search preferences
              </h2>

              <p className="mt-2 text-sm text-gray-500">
                The preferences used when these recommendations
                were originally generated.
              </p>

              <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
                <div>
                  <p className="text-sm text-gray-500">
                    Intended majors
                  </p>

                  <p className="mt-2 font-medium text-[#172B26]">
                    {search.preferences_snapshot.intended_majors.join(", ")
                      || "Not specified"}
                  </p>
                </div>

                <div>
                  <p className="text-sm text-gray-500">
                    Preferred regions
                  </p>

                  <p className="mt-2 font-medium text-[#172B26]">
                    {search.preferences_snapshot.preferred_regions.join(", ")
                      || "Any region"}
                  </p>
                </div>

                <div>
                  <p className="text-sm text-gray-500">
                    Annual tuition budget
                  </p>

                  <p className="mt-2 font-medium text-[#172B26]">
                    {formatBudget(
                      search.preferences_snapshot.annual_tuition_budget
                    )}
                  </p>
                </div>

                <div>
                  <p className="text-sm text-gray-500">
                    Scholarship preference
                  </p>

                  <p className="mt-2 font-medium capitalize text-[#172B26]">
                    {search.preferences_snapshot.scholarship_preference}
                  </p>
                </div>

                <div>
                  <p className="text-sm text-gray-500">
                    Scholarship types
                  </p>

                  <p className="mt-2 font-medium capitalize text-[#172B26]">
                    {search.preferences_snapshot.scholarship_types.join(", ")
                      || "Not specified"}
                  </p>
                </div>

                <div>
                  <p className="text-sm text-gray-500">
                    Academic credential
                  </p>

                  <p className="mt-2 font-medium text-[#172B26]">
                    {search.recommendations_snapshot.credential_type}
                  </p>
                </div>
              </div>
            </section>

            {/* Saved recommendations */}
            <section>
              <h2 className="text-2xl font-semibold text-[#172B26]">
                Your saved university matches
              </h2>

              <p className="mt-2 text-sm text-gray-500">
                {search.total_recommendations}{" "}
                {search.total_recommendations === 1
                  ? "program"
                  : "programs"}{" "}
                saved in this search
              </p>

              {search.recommendations_snapshot.discovery_warning && (
                <div className="mt-6 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm leading-6 text-amber-800">
                  {search.recommendations_snapshot.discovery_warning}
                </div>
              )}

              <div className="mt-6 grid items-start gap-6 lg:grid-cols-2">
                {search.recommendations_snapshot.recommendations.map(
                  (recommendation) => (
                    <UniversityCard
                      key={
                        recommendation.program_id !== null
                          ? `database-${recommendation.program_id}`
                          : `discovery-${recommendation.university_name}-${recommendation.program_name}`
                      }
                      recommendation={recommendation}
                    />
                  )
                )}
              </div>
            </section>
          </>
        )}
      </main>
    </div>
  );
}