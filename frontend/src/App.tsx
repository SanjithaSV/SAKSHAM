import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AppShell } from './components/AppShell';
import { AuthProvider, useAuth } from './context/AuthContext';
import { AuthPage } from './pages/AuthPage';
import { ClientCasesPage } from './pages/ClientCasesPage';
import { ClientDashboardPage } from './pages/ClientDashboardPage';
import { ClientDocumentsPage } from './pages/ClientDocumentsPage';
import { ClientProfilePage } from './pages/ClientProfilePage';
import { FindLawyerPage } from './pages/FindLawyerPage';
import { GetLegalHelpPage } from './pages/GetLegalHelpPage';
import { LandingPage } from './pages/LandingPage';
import { LawyerCasesWorkspacePage } from './pages/LawyerCasesWorkspacePage';
import { LawyerDashboardPage } from './pages/LawyerDashboardPage';
import {
  LawyerAppointmentsPage,
  LawyerCommunicationPage,
  LawyerConsultationsPage,
  LawyerDraftingPage,
  LawyerEvidenceRepositoryPage,
  LawyerProfilePage,
  LawyerResearchPage,
  LawyerTasksPage,
} from './pages/LawyerToolsPages';
import { LegalAidPage } from './pages/LegalAidPage';
import { UnderstandRightsPage } from './pages/UnderstandRightsPage';

const ProtectedRoute: React.FC<{
  allowedRole: 'CLIENT' | 'LAWYER';
  children: React.ReactNode;
}> = ({ allowedRole, children }) => {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-canvasWarm text-sm font-semibold text-charcoal-muted">
        Loading SAKSHAM...
      </div>
    );
  }
  if (!user) {
    return <Navigate to={`/auth?mode=login&role=${allowedRole}`} replace />;
  }
  if (user.role !== allowedRole) {
    return <Navigate to={user.role === 'LAWYER' ? '/lawyer/dashboard' : '/client/dashboard'} replace />;
  }
  return <AppShell>{children}</AppShell>;
};

export const App: React.FC = () => {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Public Landing & Authentication */}
          <Route path="/" element={<LandingPage />} />
          <Route path="/auth" element={<AuthPage />} />

          {/* Publicly Explorable Pages (adapt automatically into AppShell sidebar when signed in) */}
          <Route
            path="/get-help"
            element={
              <AppShell>
                <GetLegalHelpPage />
              </AppShell>
            }
          />
          <Route
            path="/rights"
            element={
              <AppShell>
                <UnderstandRightsPage />
              </AppShell>
            }
          />
          <Route
            path="/find-lawyer"
            element={
              <AppShell>
                <FindLawyerPage />
              </AppShell>
            }
          />
          <Route
            path="/legal-aid"
            element={
              <AppShell>
                <LegalAidPage />
              </AppShell>
            }
          />

          {/* Layer A: Protected Client Routes */}
          <Route
            path="/client/dashboard"
            element={
              <ProtectedRoute allowedRole="CLIENT">
                <ClientDashboardPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/client/documents"
            element={
              <ProtectedRoute allowedRole="CLIENT">
                <ClientDocumentsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/client/cases"
            element={
              <ProtectedRoute allowedRole="CLIENT">
                <ClientCasesPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/client/profile"
            element={
              <ProtectedRoute allowedRole="CLIENT">
                <ClientProfilePage />
              </ProtectedRoute>
            }
          />

          {/* Layer B: Protected Lawyer Routes */}
          <Route
            path="/lawyer/dashboard"
            element={
              <ProtectedRoute allowedRole="LAWYER">
                <LawyerDashboardPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/lawyer/cases"
            element={
              <ProtectedRoute allowedRole="LAWYER">
                <LawyerCasesWorkspacePage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/lawyer/consultations"
            element={
              <ProtectedRoute allowedRole="LAWYER">
                <LawyerConsultationsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/lawyer/evidence"
            element={
              <ProtectedRoute allowedRole="LAWYER">
                <LawyerEvidenceRepositoryPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/lawyer/research"
            element={
              <ProtectedRoute allowedRole="LAWYER">
                <LawyerResearchPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/lawyer/drafting"
            element={
              <ProtectedRoute allowedRole="LAWYER">
                <LawyerDraftingPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/lawyer/communication"
            element={
              <ProtectedRoute allowedRole="LAWYER">
                <LawyerCommunicationPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/lawyer/appointments"
            element={
              <ProtectedRoute allowedRole="LAWYER">
                <LawyerAppointmentsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/lawyer/tasks"
            element={
              <ProtectedRoute allowedRole="LAWYER">
                <LawyerTasksPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/lawyer/profile"
            element={
              <ProtectedRoute allowedRole="LAWYER">
                <LawyerProfilePage />
              </ProtectedRoute>
            }
          />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
};

export default App;
