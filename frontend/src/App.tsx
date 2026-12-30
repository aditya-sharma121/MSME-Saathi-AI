import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AppProvider, useApp } from './context/AppContext';
import { AppLayout } from './components/Layout';
import { LandingPage } from './pages/LandingPage';
import { LoginPage } from './pages/LoginPage';
import { DashboardPage } from './pages/DashboardPage';
import { VoiceAssistantPage } from './pages/VoiceAssistantPage';
import { BusinessProfilePage } from './pages/BusinessProfilePage';
import { JourneyProgressPage } from './pages/JourneyProgressPage';
import { MissingInfoPage } from './pages/MissingInfoPage';
import { DocumentChecklistPage } from './pages/DocumentChecklistPage';
import { MockApplicationPage } from './pages/MockApplicationPage';
import { KnowledgeSourcesPage } from './pages/KnowledgeSourcesPage';
import { ReferralPage } from './pages/ReferralPage';
import { TestingDashboardPage } from './pages/TestingDashboardPage';

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user } = useApp();
  if (!user) return <Navigate to="/login" replace />;
  return <AppLayout>{children}</AppLayout>;
};

export function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
          <Route path="/assistant" element={<ProtectedRoute><VoiceAssistantPage /></ProtectedRoute>} />
          <Route path="/profile" element={<ProtectedRoute><BusinessProfilePage /></ProtectedRoute>} />
          <Route path="/journey" element={<ProtectedRoute><JourneyProgressPage /></ProtectedRoute>} />
          <Route path="/missing-info" element={<ProtectedRoute><MissingInfoPage /></ProtectedRoute>} />
          <Route path="/checklist" element={<ProtectedRoute><DocumentChecklistPage /></ProtectedRoute>} />
          <Route path="/mock-application" element={<ProtectedRoute><MockApplicationPage /></ProtectedRoute>} />
          <Route path="/knowledge" element={<ProtectedRoute><KnowledgeSourcesPage /></ProtectedRoute>} />
          <Route path="/referral" element={<ProtectedRoute><ReferralPage /></ProtectedRoute>} />
          <Route path="/testing" element={<ProtectedRoute><TestingDashboardPage /></ProtectedRoute>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AppProvider>
  );
}

export default App;
