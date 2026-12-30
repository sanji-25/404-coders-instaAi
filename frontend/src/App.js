import '@/App.css';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { ThemeProvider } from './contexts/ThemeContext';
import ProtectedRoute from './components/ProtectedRoute';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import AnalysisDashboard from './pages/AnalysisDashboard';
import ComparisonDashboard from './pages/ComparisonDashboard';
import AnalyticsDashboard from './pages/AnalyticsDashboard';
import BatchAnalysis from './pages/BatchAnalysis';
import ScheduledJobsPage from './pages/ScheduledJobsPage';

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <ThemeProvider>
          <AuthProvider>
            <Routes>
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/" element={<ProtectedRoute><LandingPage /></ProtectedRoute>} />
              <Route path="/analysis" element={<ProtectedRoute><AnalysisDashboard /></ProtectedRoute>} />
              <Route path="/comparison" element={<ProtectedRoute><ComparisonDashboard /></ProtectedRoute>} />
              <Route path="/analytics" element={<ProtectedRoute><AnalyticsDashboard /></ProtectedRoute>} />
              <Route path="/batch" element={<ProtectedRoute><BatchAnalysis /></ProtectedRoute>} />
              <Route path="/scheduled-jobs" element={<ProtectedRoute><ScheduledJobsPage /></ProtectedRoute>} />
            </Routes>
          </AuthProvider>
        </ThemeProvider>
      </BrowserRouter>
    </div>
  );
}

export default App;
