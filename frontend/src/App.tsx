import { Route, Routes } from 'react-router-dom';
import { DashboardLayout } from '@/layouts/DashboardLayout';
import { Dashboard } from '@/pages/Dashboard';
import { PCArchitect } from '@/pages/PCArchitect';
import { SmartphoneAdvisor } from '@/pages/SmartphoneAdvisor';
import { MonitorAdvisor } from '@/pages/MonitorAdvisor';
import { HeadphoneAdvisor } from '@/pages/HeadphoneAdvisor';
import { SpeakerAdvisor } from '@/pages/SpeakerAdvisor';
import { TVAdvisor } from '@/pages/TVAdvisor';
import { AISetupBuilder } from '@/pages/AISetupBuilder';
import { CompareProducts } from '@/pages/CompareProducts';
import { SavedProducts } from '@/pages/SavedProducts';
import { AIAssistant } from '@/pages/AIAssistant';
import { UpgradeAdvisor } from '@/pages/UpgradeAdvisor';
import { Settings } from '@/pages/Settings';
import { NotFound } from '@/pages/NotFound';

export default function App() {
  return (
    <Routes>
      <Route element={<DashboardLayout />}>
        <Route index element={<Dashboard />} />
        <Route path="pc-architect" element={<PCArchitect />} />
        <Route path="smartphone" element={<SmartphoneAdvisor />} />
        <Route path="monitor" element={<MonitorAdvisor />} />
        <Route path="headphone" element={<HeadphoneAdvisor />} />
        <Route path="speaker" element={<SpeakerAdvisor />} />
        <Route path="tv" element={<TVAdvisor />} />
        <Route path="setup-builder" element={<AISetupBuilder />} />
        <Route path="compare" element={<CompareProducts />} />
        <Route path="saved" element={<SavedProducts />} />
        <Route path="assistant" element={<AIAssistant />} />
        <Route path="upgrade" element={<UpgradeAdvisor />} />
        <Route path="settings" element={<Settings />} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  );
}
