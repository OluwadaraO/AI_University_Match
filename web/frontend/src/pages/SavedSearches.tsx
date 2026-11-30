import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  ArrowLeft,
  GraduationCap,
  Bookmark,
  Trash2,
  LoaderCircle,
  ArrowRight,
  CalendarDays,
  MapPin,
  Wallet,
  AlertCircle,
} from "lucide-react";

import {
  getSavedSearches,
  deleteSavedSearch,
} from "../services/api";

import type {
  SavedSearchSummary,
} from "../types/savedSearch";

export default function SavedSearches() {
  const [searches, setSearches] = useState<SavedSearchSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [deletingId, setDeletingId] = useState<number | null>(null);

  useEffect(() => {
    async function loadSearches() {
      try {
        const response = await getSavedSearches();
        setSearches(response);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to retrieve your saved searches."
        );
      } finally {
        setLoading(false);
      }
    }

    loadSearches();
  }, []);

  async function handleDelete(search: SavedSearchSummary) {
    if (deletingId !== null) return;

    const confirmed = window.confirm(
      `Are you sure you want to delete "${search.name}"?`
    );

    if (!confirmed) return;

    setDeletingId(search.id);
    setError("");

    try {
      await deleteSavedSearch(search.id);

      setSearches((previous) =>
        previous.filter((item) => item.id !== search.id)
      );
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to delete your saved search."
      );
    } finally {
      setDeletingId(null);
    }
  }

  function formatDate(value: string) {
    return new Date(value).toLocaleDateString("en-US", {
      month: "long",
      day: "numeric",
      year: "numeric",
    });
  }

  function formatBudget(value: number | null) {
    if (value === null) return "Not specified";

    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      maximumFractionDigits: 0,
    }).format(value);
  }

  function formatScholarship(value: string) {
    const labels: Record<string, string> = {
      full: "Full scholarship",
      partial: "Partial scholarship",
      preferred: "Scholarship preferred",
      none: "Not required",
      unsure: "Undecided",
    };

    return labels[value] ?? value;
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
          to="/home"
          className="mb-8 inline-flex items-center gap-2 text-sm text-gray-500 hover:text-emerald-700"
        >
          <ArrowLeft size={16} />
          Back to dashboard
        </Link>

        <div className="mb-10 flex flex-wrap items-end justify-between gap-5">
          <div>
            <p className="mb-3 text-sm font-semibold tracking-wide text-emerald-700">
              YOUR UNIVERSITY JOURNEY
            </p>

            <h1 className="text-4xl font-semibold tracking-tight text-[#172B26]">
              Saved searches
            </h1>

            <p className="mt-4 max-w-2xl leading-7 text-gray-500">
              Revisit your previous university matches and
              keep track of the opportunities you have explored.
            </p>
          </div>

          <Link
            to="/recommendations"
            className="inline-flex items-center gap-2 rounded-xl bg-[#123D35] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#1B5549]"
          >
            Start a new search
            <ArrowRight size={17} />
          </Link>
        </div>

        {error && (
          <div
            role="alert"
            className="mb-6 flex items-center gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700"
          >
            <AlertCircle size={19} />
            {error}
          </div>
        )}

        {loading ? (
          <div role="status" className="py-20 text-center">
            <LoaderCircle
              size={32}
              className="mx-auto animate-spin text-emerald-700"
            />

            <p className="mt-4 text-sm text-gray-500">
              Loading your saved searches...
            </p>
          </div>
        ) : searches.length === 0 && !error ? (
          <div className="rounded-2xl border border-gray-200 bg-white px-6 py-16 text-center">
            <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl bg-[#EAF3EF] text-[#123D35]">
              <Bookmark size={30} />
            </div>

            <h2 className="mt-5 text-xl font-semibold text-[#172B26]">
              No saved searches yet
            </h2>

            <p className="mx-auto mt-3 max-w-md text-sm leading-6 text-gray-500">
              Find university matches and save the results
              you would like to revisit later.
            </p>

            <Link
              to="/recommendations"
              className="mt-6 inline-flex items-center gap-2 rounded-xl bg-[#123D35] px-5 py-3 text-sm font-semibold text-white hover:bg-[#1B5549]"
            >
              Explore universities
              <ArrowRight size={17} />
            </Link>
          </div>
        ) : (
          <div className="grid items-start gap-6 md:grid-cols-2">
            {searches.map((search) => {
              const preferences = search.preferences_snapshot;

              return (
                <article
                  key={search.id}
                  className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm transition hover:shadow-md"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex min-w-0 items-start gap-3">
                      <div className="shrink-0 rounded-xl bg-[#EAF3EF] p-3 text-[#123D35]">
                        <Bookmark size={21} />
                      </div>

                      <div className="min-w-0">
                        <h2 className="break-words text-lg font-semibold text-[#172B26]">
                          {search.name}
                        </h2>

                        <div className="mt-2 flex items-center gap-2 text-xs text-gray-500">
                          <CalendarDays size={14} />
                          Saved {formatDate(search.created_at)}
                        </div>
                      </div>
                    </div>

                    <button
                      type="button"
                      disabled={deletingId !== null}
                      onClick={() => handleDelete(search)}
                      aria-label={`Delete ${search.name}`}
                      title="Delete saved search"
                      className="rounded-lg p-2 text-gray-400 transition hover:bg-red-50 hover:text-red-600 disabled:opacity-50"
                    >
                      {deletingId === search.id ? (
                        <LoaderCircle
                          size={18}
                          className="animate-spin"
                        />
                      ) : (
                        <Trash2 size={18} />
                      )}
                    </button>
                  </div>

                  <div className="mt-5 flex flex-wrap gap-2">
                    {preferences.intended_majors.map((major) => (
                      <span
                        key={major}
                        className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-medium text-emerald-800"
                      >
                        {major}
                      </span>
                    ))}
                  </div>

                  <div className="mt-5 grid grid-cols-2 gap-4 rounded-xl bg-[#FAFAF7] p-4">
                    <div>
                      <p className="text-xs text-gray-500">
                        University matches
                      </p>

                      <p className="mt-1 text-lg font-semibold text-[#172B26]">
                        {search.total_recommendations}
                      </p>
                    </div>

                    <div>
                      <p className="flex items-center gap-1 text-xs text-gray-500">
                        <Wallet size={14} />
                        Annual budget
                      </p>

                      <p className="mt-1 font-semibold text-[#172B26]">
                        {formatBudget(preferences.annual_tuition_budget)}
                      </p>
                    </div>

                    <div>
                      <p className="flex items-center gap-1 text-xs text-gray-500">
                        <MapPin size={14} />
                        Preferred regions
                      </p>

                      <p className="mt-1 text-sm font-medium text-gray-700">
                        {preferences.preferred_regions.length > 0
                          ? preferences.preferred_regions.join(", ")
                          : "Any region"}
                      </p>
                    </div>

                    <div>
                      <p className="text-xs text-gray-500">
                        Scholarship preference
                      </p>

                      <p className="mt-1 text-sm font-medium text-gray-700">
                        {formatScholarship(
                          preferences.scholarship_preference
                        )}
                      </p>
                    </div>
                  </div>

                  <Link
                    to={`/saved-searches/${search.id}`}
                    className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl bg-[#123D35] px-4 py-3 text-sm font-semibold text-white transition hover:bg-[#1B5549]"
                  >
                    View saved results
                    <ArrowRight size={16} />
                  </Link>
                </article>
              );
            })}
          </div>
        )}
      </main>
    </div>
  );
}