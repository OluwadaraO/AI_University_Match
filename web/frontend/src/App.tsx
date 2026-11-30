import {
  Navigate,
  Outlet,
  Route,
  Routes,
} from "react-router-dom";

import SignUp from "./pages/SignUp";
import Login from "./pages/Login";
import Onboarding from "./pages/Onboarding";
import OnboardingAcademics from "./pages/OnboardingAcademics";
import OnboardingResults from "./pages/OnboardingResults";
import Home from "./pages/Home";
import Profile from "./pages/Profile";
import Recommendations from "./pages/Recommendations";
import Preferences from "./pages/Preferences";
import SavedSearches from "./pages/SavedSearches";
import SavedSearchDetails from "./pages/SavedSearchDetails";

function ProtectedRoute() {
  const token = sessionStorage.getItem("access_token");

  if (!token) {
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
}

function App() {
  return (
    <Routes>
      <Route
        path="/"
        element={<Navigate to="/signup" replace />}
      />

      <Route path="/signup" element={<SignUp />} />
      <Route path="/login" element={<Login />} />

      <Route element={<ProtectedRoute />}>
        <Route
          path="/onboarding"
          element={<Onboarding />}
        />

        <Route
          path="/onboarding/academics"
          element={<OnboardingAcademics />}
        />

        <Route
          path="/onboarding/results"
          element={<OnboardingResults />}
        />

        <Route path="/home" element={<Home />} />

        <Route
          path="/recommendations"
          element={<Recommendations />}
        />

        <Route path="/profile" element={<Profile />} />

        <Route
          path="/preferences"
          element={<Preferences />}
        />

        <Route
          path="/saved-searches"
          element={<SavedSearches />}
        />

        <Route
          path="/saved-searches/:searchId"
          element={<SavedSearchDetails />}
        />
      </Route>

      <Route
        path="*"
        element={<Navigate to="/signup" replace />}
      />

    </Routes>
  );
}

export default App;