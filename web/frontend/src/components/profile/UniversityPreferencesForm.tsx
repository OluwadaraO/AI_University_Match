import { useState } from "react";
import {
  GraduationCap,
  MapPin,
  Wallet,
  Award,
  Check,
  Plus,
  X,
} from "lucide-react";

import type {
  StudentPreferences,
  Region,
  ScholarshipPreference,
  ScholarshipType,
} from "../../types/preferences";


const MAJORS = [
  "Computer Science",
  "Computer Engineering",
  "Data Science",
  "Electrical Engineering",
  "Mechanical Engineering",
  "Civil Engineering",
  "Biology",
  "Chemistry",
  "Business Administration",
  "Economics",
  "Accounting",
  "Finance",
  "Psychology",
  "Political Science",
  "Nursing",
  "Public Health",
  "Mathematics",
  "Physics",
];

const REGIONS: Region[] = [
  "Northeast",
  "South",
  "Midwest",
  "West",
];

const SCHOLARSHIP_OPTIONS: {
  value: ScholarshipPreference;
  label: string;
  description: string;
}[] = [
  {
    value: "full",
    label: "I need a full scholarship",
    description: "I need funding that covers my tuition.",
  },
  {
    value: "partial",
    label: "I need a partial scholarship",
    description: "I can contribute toward some of my tuition.",
  },
  {
    value: "preferred",
    label: "Scholarships are preferred",
    description: "Funding would help but is not required.",
  },
  {
    value: "none",
    label: "I don't need financial assistance",
    description: "I can fund my education independently.",
  },
  {
    value: "unsure",
    label: "I'm not sure yet",
    description: "I'm still exploring my options.",
  },
];

const SCHOLARSHIP_TYPES: {
  value: ScholarshipType;
  label: string;
}[] = [
  { value: "merit", label: "Merit-based" },
  { value: "need", label: "Need-based" },
  { value: "external", label: "External scholarships" },
];

const DEFAULT_PREFERENCES: StudentPreferences = {
  intended_majors: [],
  preferred_regions: [],
  annual_tuition_budget: null,
  scholarship_preference: "unsure",
  scholarship_types: [],
};

interface Props {
  initialValues?: StudentPreferences;
  onSubmit: (preferences: StudentPreferences) => Promise<void>;
  onSkip?: () => void;
  submitLabel?: string;
}


export default function UniversityPreferencesForm({
  initialValues,
  onSubmit,
  onSkip,
  submitLabel = "Save preferences",
}: Props) {

  const [preferences, setPreferences] =
    useState<StudentPreferences>(
      initialValues ?? DEFAULT_PREFERENCES
    );

  const [customMajor, setCustomMajor] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  function update<K extends keyof StudentPreferences>(
    key: K,
    value: StudentPreferences[K]
  ) {
    setPreferences((previous) => ({
      ...previous,
      [key]: value,
    }));
  }

  function toggleMajor(major: string) {
    const selected = preferences.intended_majors;

    if (selected.includes(major)) {
      update(
        "intended_majors",
        selected.filter((item) => item !== major)
      );
      return;
    }

    if (selected.length >= 6) return;

    update("intended_majors", [...selected, major]);
  }

  function addCustomMajor() {
    const major = customMajor.trim();

    if (!major || major.length > 100) return;

    if (preferences.intended_majors.length >= 6) return;

    if (
      preferences.intended_majors.some(
        (item) => item.toLowerCase() === major.toLowerCase()
      )
    ) {
      return;
    }

    toggleMajor(major);
    setCustomMajor("");
  }

  function toggleRegion(region: Region) {
    const selected = preferences.preferred_regions;

    update(
      "preferred_regions",
      selected.includes(region)
        ? selected.filter((item) => item !== region)
        : [...selected, region]
    );
  }

  function toggleScholarshipType(type: ScholarshipType) {
    const selected = preferences.scholarship_types;

    update(
      "scholarship_types",
      selected.includes(type)
        ? selected.filter((item) => item !== type)
        : [...selected, type]
    );
  }

  async function handleSubmit(
    event: React.FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();

    setSaving(true);
    setError("");

    try {
      await onSubmit(preferences);
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Something went wrong."
      );
    } finally {
      setSaving(false);
    }
  }

  const optionClass = (selected: boolean) =>
    `rounded-xl border px-4 py-2.5 text-sm transition
    ${
      selected
        ? "border-[#123D35] bg-[#E8F1ED] text-[#123D35]"
        : "border-gray-200 bg-white text-gray-600 hover:border-[#123D35]"
    }`;

  return (
    <form onSubmit={handleSubmit} className="space-y-8">

      {/* Intended majors */}

      <section className="rounded-2xl border border-gray-200 bg-white p-6">

        <div className="mb-5 flex items-start gap-3">
          <GraduationCap className="mt-1 text-[#123D35]" />

          <div>
            <h2 className="text-lg font-semibold">
              What would you like to study?
            </h2>

            <p className="mt-1 text-sm text-gray-500">
              Select up to six intended majors.
            </p>
          </div>
        </div>

        <div className="flex flex-wrap gap-2">
          {MAJORS.map((major) => {
            const selected =
              preferences.intended_majors.includes(major);

            return (
              <button
                key={major}
                type="button"
                aria-pressed={selected}
                disabled={
                  !selected &&
                  preferences.intended_majors.length >= 6
                }
                onClick={() => toggleMajor(major)}
                className={`${optionClass(selected)}
                  disabled:cursor-not-allowed
                  disabled:opacity-40`}
              >
                {major}
              </button>
            );
          })}
        </div>

        <div className="mt-4 flex gap-2">
          <input
            value={customMajor}
            maxLength={100}
            onChange={(event) =>
              setCustomMajor(event.target.value)
            }
            placeholder="Can't find your major?"
            className="min-w-0 flex-1 rounded-xl border
              border-gray-200 px-4 py-3 text-sm"
          />

          <button
            type="button"
            onClick={addCustomMajor}
            disabled={
              !customMajor.trim() ||
              preferences.intended_majors.length >= 6
            }
            className="flex items-center gap-2 rounded-xl
              bg-[#123D35] px-4 text-white
              disabled:opacity-40"
          >
            <Plus size={16} />
            Add
          </button>
        </div>

        <div className="mt-4 flex flex-wrap gap-2">
          {preferences.intended_majors.map((major) => (
            <span
              key={major}
              className="flex items-center gap-2 rounded-full
                bg-[#E8F1ED] px-3 py-1.5 text-sm text-[#123D35]"
            >
              {major}

              <button
                type="button"
                aria-label={`Remove ${major}`}
                onClick={() => toggleMajor(major)}
              >
                <X size={14} />
              </button>
            </span>
          ))}
        </div>

        <p className="mt-3 text-xs text-gray-500">
          {preferences.intended_majors.length} of 6 selected
        </p>

      </section>


      {/* Location preferences */}

      <section className="rounded-2xl border border-gray-200 bg-white p-6">

        <div className="mb-5 flex items-start gap-3">
          <MapPin className="mt-1 text-[#123D35]" />

          <div>
            <h2 className="text-lg font-semibold">
              Where would you like to study?
            </h2>

            <p className="mt-1 text-sm text-gray-500">
              Select your preferred regions in the United States.
            </p>
          </div>
        </div>

        <div className="flex flex-wrap gap-2">

          <button
            type="button"
            aria-pressed={
              preferences.preferred_regions.length === 0
            }
            onClick={() => update("preferred_regions", [])}
            className={optionClass(
              preferences.preferred_regions.length === 0
            )}
          >
            Anywhere in the US
          </button>

          {REGIONS.map((region) => (
            <button
              key={region}
              type="button"
              aria-pressed={
                preferences.preferred_regions.includes(region)
              }
              onClick={() => toggleRegion(region)}
              className={optionClass(
                preferences.preferred_regions.includes(region)
              )}
            >
              {region}
            </button>
          ))}

        </div>

      </section>


      {/* Tuition budget */}

      <section className="rounded-2xl border border-gray-200 bg-white p-6">

        <div className="mb-5 flex items-start gap-3">
          <Wallet className="mt-1 text-[#123D35]" />

          <div>
            <h2 className="text-lg font-semibold">
              What is your annual tuition budget?
            </h2>

            <p className="mt-1 text-sm text-gray-500">
              Enter how much you can contribute toward
              tuition each year, in US dollars.
            </p>
          </div>
        </div>

        <div className="flex items-center rounded-xl border
          border-gray-200 px-4">

          <span className="text-gray-500">$</span>

          <input
            type="number"
            min={0}
            max={200000}
            step={1}
            placeholder="e.g. 10000"
            aria-label="Annual tuition budget in USD"
            value={preferences.annual_tuition_budget ?? ""}
            onChange={(event) =>
              update(
                "annual_tuition_budget",
                event.target.value === ""
                  ? null
                  : Number(event.target.value)
              )
            }
            className="w-full bg-transparent px-3 py-3
              outline-none"
          />

          <span className="text-sm text-gray-500">USD</span>
        </div>

        <p className="mt-3 text-xs text-gray-500">
          Enter 0 if you cannot contribute toward tuition.
          Leave blank if you are unsure.
          Housing and living expenses are not included.
        </p>

      </section>


      {/* Scholarships */}

      <section className="rounded-2xl border border-gray-200 bg-white p-6">

        <div className="mb-5 flex items-start gap-3">
          <Award className="mt-1 text-[#123D35]" />

          <div>
            <h2 className="text-lg font-semibold">
              Will you need financial assistance?
            </h2>

            <p className="mt-1 text-sm text-gray-500">
              Help us understand your funding needs.
            </p>
          </div>
        </div>

        <div className="space-y-3">

          {SCHOLARSHIP_OPTIONS.map((option) => {
            const selected =
              preferences.scholarship_preference === option.value;

            return (
              <button
                key={option.value}
                type="button"
                aria-pressed={selected}
                onClick={() =>
                  setPreferences((previous) => ({
                    ...previous,
                    scholarship_preference: option.value,
                    scholarship_types:
                      option.value === "none"
                        ? []
                        : previous.scholarship_types,
                  }))
                }
                className={`flex w-full items-center
                  justify-between rounded-xl border p-4
                  text-left transition
                  ${
                    selected
                      ? "border-[#123D35] bg-[#E8F1ED]"
                      : "border-gray-200 hover:border-[#123D35]"
                  }`}
              >
                <div>
                  <p className="font-medium">
                    {option.label}
                  </p>

                  <p className="mt-1 text-sm text-gray-500">
                    {option.description}
                  </p>
                </div>

                {selected && (
                  <Check
                    size={20}
                    className="shrink-0 text-[#123D35]"
                  />
                )}
              </button>
            );
          })}

        </div>

        {preferences.scholarship_preference !== "none" && (
          <div className="mt-6">

            <h3 className="mb-3 text-sm font-semibold">
              What types of scholarships interest you?
            </h3>

            <div className="flex flex-wrap gap-2">
              {SCHOLARSHIP_TYPES.map((type) => (
                <button
                  key={type.value}
                  type="button"
                  aria-pressed={
                    preferences.scholarship_types.includes(type.value)
                  }
                  onClick={() =>
                    toggleScholarshipType(type.value)
                  }
                  className={optionClass(
                    preferences.scholarship_types.includes(type.value)
                  )}
                >
                  {type.label}
                </button>
              ))}
            </div>

          </div>
        )}

      </section>

      {error && (
        <div role="alert" className="rounded-xl bg-red-50
          p-4 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="flex items-center justify-end gap-4">

        {onSkip && (
          <button
            type="button"
            disabled={saving}
            onClick={onSkip}
            className="px-4 py-3 text-sm text-gray-500"
          >
            Skip for now
          </button>
        )}

        <button
          type="submit"
          disabled={saving}
          className="rounded-xl bg-[#123D35] px-6 py-3
            font-medium text-white disabled:opacity-50"
        >
          {saving ? "Saving..." : submitLabel}
        </button>

      </div>

    </form>
  );
}