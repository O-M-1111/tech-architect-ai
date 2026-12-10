import { Route, Routes } from 'react-router-dom';
import { DashboardLayout } from '@/layouts/DashboardLayout';
import { Dashboard } from '@/pages/Dashboard';
import { PCArchitect } from '@/pages/PCArchitect';
import { LaptopAdvisor } from '@/pages/LaptopAdvisor';
import { SmartphoneAdvisor } from '@/pages/SmartphoneAdvisor';
import { MonitorAdvisor } from '@/pages/MonitorAdvisor';
import { KeyboardAdvisor } from '@/pages/KeyboardAdvisor';
import { MouseAdvisor } from '@/pages/MouseAdvisor';
import { HeadphoneAdvisor } from '@/pages/HeadphoneAdvisor';
import { SpeakerAdvisor } from '@/pages/SpeakerAdvisor';
import { TVAdvisor } from '@/pages/TVAdvisor';
import { AISetupBuilder } from '@/pages/AISetupBuilder';
import { CompareProducts } from '@/pages/CompareProducts';
import { SearchResults } from '@/pages/SearchResults';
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
        <Route path="laptop" element={<LaptopAdvisor />} />
        <Route path="smartphone" element={<SmartphoneAdvisor />} />
        <Route path="monitor" element={<MonitorAdvisor />} />
        <Route path="keyboard" element={<KeyboardAdvisor />} />
        <Route path="mouse" element={<MouseAdvisor />} />
        <Route path="headphone" element={<HeadphoneAdvisor />} />
        <Route path="speaker" element={<SpeakerAdvisor />} />
        <Route path="tv" element={<TVAdvisor />} />
        <Route path="setup-builder" element={<AISetupBuilder />} />
        <Route path="compare" element={<CompareProducts />} />
        <Route path="search" element={<SearchResults />} />
        <Route path="saved" element={<SavedProducts />} />
        <Route path="assistant" element={<AIAssistant />} />
        <Route path="upgrade" element={<UpgradeAdvisor />} />
        <Route path="settings" element={<Settings />} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  );
}
