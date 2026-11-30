import { useState } from "react";
import { Link, Navigate } from "react-router-dom";

import {
  ArrowLeft,
  GraduationCap,
  Sparkles,
  LoaderCircle,
  Compass,
  AlertCircle,
  SlidersHorizontal,
  Bookmark,
  CheckCircle2,
} from "lucide-react";

import {
  getRecommendations,
  saveSearch,
} from "../services/api";

import UniversityCard from "../components/recommendations/UniversityCard";

import type {
  RecommendationResponse,
} from "../types/recommendation";

export default function Recommendations() {
  const [data, setData] =
    useState<RecommendationResponse | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [searchName, setSearchName] = useState("");
  const [showSaveForm, setShowSaveForm] = useState(false);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState("");
  const [saveSuccess, setSaveSuccess] = useState(false);

  async function handleGenerate() {
    if (loading || saving) return;

    setSaveSuccess(false);
    setSaveError("");
    setShowSaveForm(false);
    setSearchName("");

    setLoading(true);
    setError("");
    setData(null);

    try {
      // An empty major tells the backend to use
      // the student's saved university preferences.
      const response = await getRecommendations("", true);

      setData(response);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Something went wrong. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  const handleSaveSearch = async () => {
    if (!data || data.recommendations.length === 0 || saving) {
      return;
    }

    if (!searchName.trim()) {
      setSaveError("Please enter a name for your search.");
      return;
    }

    setSaving(true);
    setSaveError("");
    setSaveSuccess(false);

    try {
      await saveSearch({
        name: searchName.trim(),
        recommendations_snapshot: data,
      });

      setSaveSuccess(true);
      setShowSaveForm(false);
    } catch (err) {
      setSaveError(
        err instanceof Error
          ? err.message
          : "Unable to save your search. Please try again."
      );
    } finally {
      setSaving(false);
    }
  };

  if (!sessionStorage.getItem("access_token")) {
    return <Navigate to="/login" replace />;
  }

  return (
    <div className="min-h-screen bg-[#FAFAF7]">

      {/* Header */}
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

        {/* Back navigation */}
        <Link
          to="/home"
          className="mb-8 inline-flex items-center gap-2 text-sm text-gray-500 hover:text-emerald-700"
        >
          <ArrowLeft size={16} />
          Back to dashboard
        </Link>

        <Link
        to="/saved-searches"
        className="mb-8 ml-6 inline-flex items-center gap-2 text-sm font-medium text-emerald-700 hover:underline"
        >
        <Bookmark size={16} />
        Saved searches
        </Link>

        {/* Introduction */}
        <div className="mb-8">
          <p className="mb-3 text-sm font-semibold tracking-wide text-emerald-700">
            DISCOVER YOUR OPTIONS
          </p>

          <h1 className="text-4xl font-semibold tracking-tight text-[#172B26]">
            Find your university
          </h1>

          <p className="mt-4 max-w-2xl leading-7 text-gray-500">
            Discover universities based on your academic
            background, intended majors, preferred locations,
            tuition budget and scholarship needs.
            Understand your options before applying.
          </p>
        </div>

        {/* Recommendation controls */}
        <div className="rounded-2xl border border-gray-200 bg-white p-6">

          <div className="flex flex-col gap-6 sm:flex-row sm:items-center sm:justify-between">

            <div className="flex items-start gap-4">
              <div className="rounded-xl bg-[#EAF3EF] p-3 text-[#123D35]">
                <SlidersHorizontal size={24} />
              </div>

              <div>
                <h2 className="font-semibold text-[#172B26]">
                  Personalized for you
                </h2>

                <p className="mt-2 max-w-lg text-sm leading-6 text-gray-500">
                  We'll use your academic profile and saved
                  university preferences to find relevant
                  programs and evaluate your financial options.
                </p>

                <Link
                  to="/preferences"
                  className="mt-3 inline-flex items-center gap-2 text-sm font-medium text-emerald-700 hover:underline"
                >
                  Edit my preferences
                </Link>
              </div>
            </div>

            <button
              onClick={handleGenerate}
              disabled={loading || saving}
              className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-[#123D35] px-6 py-3 text-sm font-semibold text-white transition hover:bg-[#1B5549] disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading ? (
                <LoaderCircle
                  size={18}
                  className="animate-spin"
                />
              ) : (
                <Sparkles size={18} />
              )}

              {loading
                ? "Finding your matches..."
                : data
                  ? "Refresh my matches"
                  : "Find my matches"}
            </button>
          </div>
        </div>

        {/* Error */}
        {error && (
          <div
            role="alert"
            className="mt-6 rounded-xl border border-red-200 bg-red-50 p-5"
          >
            <div className="flex items-center gap-2 text-red-700">
              <AlertCircle size={19} />

              <p className="text-sm font-medium">
                {error}
              </p>
            </div>

            <Link
              to="/profile"
              className="mt-3 inline-block text-sm font-medium text-red-700 underline"
            >
              Review your academic profile
            </Link>
          </div>
        )}

        {/* Loading */}
        {loading && (
          <div
            role="status"
            className="py-20 text-center"
          >
            <LoaderCircle
              size={36}
              className="mx-auto animate-spin text-emerald-700"
            />

            <h2 className="mt-5 text-lg font-semibold text-gray-800">
              Finding universities for you
            </h2>

            <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-gray-500">
                We're reviewing your academic results, searching
                university websites and evaluating your preferences.
                This may take a minute or longer.
            </p>
          </div>
        )}

        {/* Initial state */}
        {!data && !loading && !error && (
          <div className="py-20 text-center">
            <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl bg-[#EAF3EF]">
              <Compass
                size={30}
                className="text-emerald-700"
              />
            </div>

            <h2 className="mt-5 text-xl font-semibold text-gray-800">
              Your next chapter starts here
            </h2>

            <p className="mx-auto mt-3 max-w-md text-sm leading-6 text-gray-500">
              Explore university programs that align with
              your interests, academic background and
              financial needs.
            </p>
          </div>
        )}

        {/* Recommendations */}
        {data && (
          <section className="mt-10">

            <h2 className="text-2xl font-semibold text-[#172B26]">
              Your university matches
            </h2>

            <p className="mt-2 text-sm text-gray-500">
              {data.total_recommendations}{" "}
              {data.total_recommendations === 1
                ? "program"
                : "programs"}{" "}
              found
              {" · "}
              Based on your {data.credential_type} results
              and available preferences
            </p>

            {data.discovery_warning && (
                <div
                    role="status"
                    className="mt-6 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm leading-6 text-amber-800"
                >
                    {data.discovery_warning}
                </div>
            )}

            {data.recommendations.length > 0 && (
              <div className="mt-6 space-y-4">
                <button
                  type="button"
                  disabled={saveSuccess || loading || saving}
                  onClick={() => {
                    setShowSaveForm(!showSaveForm);
                    setSaveError("");
                    if (!searchName) {
                      const majors = data.preferences_snapshot.intended_majors;
                      setSearchName(
                        majors.length
                          ? `${majors.join(", ")} University Search`.slice(0, 150)
                          : "My University Search"
                      );
                    }
                  }}
                  className="inline-flex items-center gap-2 rounded-xl bg-[#123D35] px-5 py-3 text-sm font-semibold text-white hover:bg-[#1B5549] disabled:opacity-60"
                >
                  {saveSuccess ? <CheckCircle2 size={18} /> : <Bookmark size={18} />}
                  {saveSuccess ? "Search saved" : "Save search"}
                </button>

                {showSaveForm && (
                  <form
                    onSubmit={(event) => {
                      event.preventDefault();
                      void handleSaveSearch();
                    }}
                    className="rounded-2xl border border-emerald-100 bg-white p-5 shadow-sm"
                  >
                    <h3 className="font-semibold text-[#172B26]">Save your university search</h3>
                    <p className="mt-1 text-sm text-gray-500">
                      Give your search a name so you can revisit these recommendations later.
                    </p>
                    <label htmlFor="search-name" className="mb-2 mt-4 block text-sm font-medium text-gray-700">
                      Search name
                    </label>
                    <input
                      id="search-name"
                      type="text"
                      value={searchName}
                      maxLength={150}
                      required
                      disabled={saving}
                      onChange={(event) => setSearchName(event.target.value)}
                      className="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none focus:border-emerald-500 focus:ring-2 focus:ring-emerald-100"
                      placeholder="Enter a search name"
                    />
                    {saveError && <p role="alert" className="mt-3 text-sm text-red-600">{saveError}</p>}
                    <div className="mt-4 flex flex-wrap justify-end gap-3">
                      <button
                        type="button"
                        disabled={saving}
                        onClick={() => { setShowSaveForm(false); setSaveError(""); }}
                        className="rounded-xl border border-gray-200 px-4 py-2.5 text-sm font-medium text-gray-600 hover:bg-gray-50"
                      >
                        Cancel
                      </button>
                      <button
                        type="submit"
                        disabled={saving || !searchName.trim() || loading}
                        className="inline-flex items-center gap-2 rounded-xl bg-[#123D35] px-4 py-2.5 text-sm font-semibold text-white hover:bg-[#1B5549] disabled:opacity-50"
                      >
                        {saving && <LoaderCircle size={16} className="animate-spin" />}
                        {saving ? "Saving..." : "Save search"}
                      </button>
                    </div>
                  </form>
                )}
                {saveSuccess && (
                  <div role="status" className="flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-700">
                    <CheckCircle2 size={18} />
                    Your search has been saved successfully.
                  </div>
                )}
              </div>
            )}

            {/* No matching programs */}
            {data.recommendations.length === 0 ? (
              <div className="mt-6 rounded-2xl border border-gray-200 bg-white p-10 text-center">

                <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-xl bg-gray-100">
                  <Compass
                    size={26}
                    className="text-gray-500"
                  />
                </div>

                <h3 className="mt-4 font-semibold text-gray-800">
                  No matching programs found
                </h3>

                <p className="mx-auto mt-3 max-w-md text-sm leading-6 text-gray-500">
                    We couldn't find university programs matching your
                    intended majors from the available sources.
                    This does not mean you are ineligible for admission.
                    Try refreshing your matches or reviewing your
                    university preferences.
                </p>

                <Link
                  to="/preferences"
                  className="mt-5 inline-flex items-center justify-center gap-2 rounded-xl border border-[#123D35] px-5 py-3 text-sm font-medium text-[#123D35] transition hover:bg-[#EAF3EF]"
                >
                  <SlidersHorizontal size={16} />
                  Review my preferences
                </Link>
              </div>
            ) : (
              <div className="mt-6 grid items-start gap-6 lg:grid-cols-2">
                {data.recommendations.map((recommendation) => (
                    <UniversityCard
                        key={
                        recommendation.program_id !== null
                            ? `database-${recommendation.program_id}`
                            : `discovery-${recommendation.university_name}-${recommendation.program_name}`
                        }
                        recommendation={recommendation}
                    />
                ))}
              </div>
            )}
          </section>
        )}
      </main>
    </div>
  );
}
