import { Routes, Route, Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '@/contexts/AuthContext'
import AppLayout from '@/components/layouts/AppLayout'
import AuthLayout from '@/components/layouts/AuthLayout'
import Landing from '@/pages/Landing'
import Login from '@/pages/Login'
import Register from '@/pages/Register'
import ForgotPassword from '@/pages/ForgotPassword'
import Dashboard from '@/pages/Dashboard'
import Discovery from '@/pages/Discovery'
import LeadQueue from '@/pages/LeadQueue'
import LeadDetails from '@/pages/LeadDetails'
import StoreDetails from '@/pages/StoreDetails'
import Stores from '@/pages/Stores'
import AuditViewer from '@/pages/AuditViewer'
import Audits from '@/pages/Audits'
import EvidenceExplorer from '@/pages/EvidenceExplorer'
import QualificationViewer from '@/pages/QualificationViewer'
import Qualifications from '@/pages/Qualifications'
import OpportunityTimeline from '@/pages/OpportunityTimeline'
import ReportViewer from '@/pages/ReportViewer'
import Reports from '@/pages/Reports'
import PDFViewer from '@/pages/PDFViewer'
import OutreachReview from '@/pages/OutreachReview'
import Outreach from '@/pages/Outreach'
import CampaignManager from '@/pages/CampaignManager'
import Automation from '@/pages/Automation'
import Jobs from '@/pages/Jobs'
import Metrics from '@/pages/Metrics'
import Analytics from '@/pages/Analytics'
import Settings from '@/pages/Settings'
import Profile from '@/pages/Profile'
import Billing from '@/pages/Billing'
import Organizations from '@/pages/Organizations'
import TeamMembers from '@/pages/TeamMembers'
import ApiKeys from '@/pages/ApiKeys'
import Logs from '@/pages/Logs'
import Notifications from '@/pages/Notifications'
import NotFound from '@/pages/NotFound'

function ProtectedRoute() {
  const { isAuthenticated, isLoading } = useAuth()

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
      </div>
    )
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return <AppLayout><Outlet /></AppLayout>
}

function PublicRoute() {
  const { isAuthenticated, isLoading } = useAuth()

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
      </div>
    )
  }

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />
  }

  return <AuthLayout><Outlet /></AuthLayout>
}

export default function App() {
  return (
    <Routes>
      {/* Public routes */}
      <Route path="/" element={<Landing />} />
      <Route element={<PublicRoute />}>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/forgot-password" element={<ForgotPassword />} />
      </Route>

      {/* Protected routes */}
      <Route element={<ProtectedRoute />}>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/discovery" element={<Discovery />} />
        <Route path="/leads" element={<LeadQueue />} />
        <Route path="/leads/:id" element={<LeadDetails />} />
        <Route path="/stores" element={<Stores />} />
        <Route path="/stores/:id" element={<StoreDetails />} />
        <Route path="/audits" element={<Audits />} />
        <Route path="/audit/:id" element={<AuditViewer />} />
        <Route path="/evidence/:id" element={<EvidenceExplorer />} />
        <Route path="/qualification" element={<Qualifications />} />
        <Route path="/qualification/:storeId" element={<QualificationViewer />} />
        <Route path="/opportunities" element={<OpportunityTimeline />} />
        <Route path="/reports" element={<Reports />} />
        <Route path="/reports/:id" element={<ReportViewer />} />
        <Route path="/reports/:id/pdf" element={<PDFViewer />} />
        <Route path="/outreach" element={<Outreach />} />
        <Route path="/outreach/:leadId" element={<OutreachReview />} />
        <Route path="/campaigns" element={<CampaignManager />} />
        <Route path="/automation" element={<Automation />} />
        <Route path="/jobs" element={<Jobs />} />
        <Route path="/metrics" element={<Metrics />} />
        <Route path="/analytics" element={<Analytics />} />
        <Route path="/settings" element={<Settings />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/billing" element={<Billing />} />
        <Route path="/organizations" element={<Organizations />} />
        <Route path="/team" element={<TeamMembers />} />
        <Route path="/api-keys" element={<ApiKeys />} />
        <Route path="/logs" element={<Logs />} />
        <Route path="/notifications" element={<Notifications />} />
      </Route>

      {/* Catch all */}
      <Route path="*" element={<NotFound />} />
    </Routes>
  )
}
