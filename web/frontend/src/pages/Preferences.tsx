import { useEffect, useState } from "react";
import {
  Link,
  Navigate,
  useNavigate,
} from "react-router-dom";

import {
  ArrowLeft,
  Compass,
  LoaderCircle,
} from "lucide-react";

import UniversityPreferencesForm from
  "../components/profile/UniversityPreferencesForm";

import {
  getStudentPreferences,
  saveStudentPreferences,
} from "../services/api";

import type {
  StudentPreferences,
} from "../types/preferences";


export default function Preferences() {

  const navigate = useNavigate();

  const token = sessionStorage.getItem("access_token");

  const [preferences, setPreferences] =
    useState<StudentPreferences | undefined>();

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {

    if (!token) return;

    async function loadPreferences() {
      try {
        const data = await getStudentPreferences();

        if (data) {
          const { id, student_id, ...values } = data;

          setPreferences(values);
        }
      } catch (error) {
        setError(
          error instanceof Error
            ? error.message
            : "Unable to load preferences."
        );
      } finally {
        setLoading(false);
      }
    }

    loadPreferences();

  }, [token]);

  async function handleSave(values: StudentPreferences) {
    await saveStudentPreferences(values);
    navigate("/home");
  }

  if (!token) {
    return <Navigate to="/login" replace />;
  }

  return (
    <div className="min-h-screen bg-[#FAFAF7]">

      <header className="border-b border-gray-200 bg-white">
        <div className="mx-auto flex max-w-4xl
          items-center px-6 py-5">

          <Link
            to="/home"
            className="flex items-center gap-2
              text-sm text-[#123D35]"
          >
            <ArrowLeft size={18} />
            Back to dashboard
          </Link>

        </div>
      </header>

      <main className="mx-auto max-w-4xl px-6 py-10">

        <div className="mb-8">

          <div className="mb-4 inline-flex rounded-2xl
            bg-[#E8F1ED] p-4 text-[#123D35]">
            <Compass size={28} />
          </div>

          <h1 className="text-3xl font-bold text-[#123D35]">
            Find your ideal university
          </h1>

          <p className="mt-3 text-gray-600">
            Tell us about your interests, goals and financial
            needs so we can personalize your university matches.
          </p>

        </div>

        {loading ? (
          <div className="flex items-center justify-center py-16">
            <LoaderCircle className="animate-spin text-[#123D35]" />
          </div>
        ) : error ? (
          <div className="rounded-xl bg-red-50 p-5 text-red-700">
            <p>{error}</p>

            <Link to="/profile" className="mt-3 block underline">
              View your student profile
            </Link>
          </div>
        ) : (
          <UniversityPreferencesForm
            initialValues={preferences}
            onSubmit={handleSave}
          />
        )}

      </main>

    </div>
  );
}