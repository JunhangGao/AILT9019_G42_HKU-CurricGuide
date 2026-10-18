import { Toaster } from '@/components/ui/sonner';
import { TooltipProvider } from '@/components/ui/tooltip';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { BrowserRouter, Route, Routes, useLocation } from 'react-router-dom';
import { useEffect } from 'react';
import BlogRoutes from './blog-routes';
import Index from './pages/Index';
import AskPage from './pages/AskPage';
import CorpusPage from './pages/CorpusPage';
import EvaluatePage from './pages/EvaluatePage';
import ReadmePage from './pages/ReadmePage';
import AuthCallback from './pages/AuthCallback';
import AuthError from './pages/AuthError';
import AppHeader from './components/curriculum/AppHeader';
import ScopeRibbon from './components/curriculum/ScopeRibbon';
// MODULE_IMPORTS_START
// MODULE_IMPORTS_END

const queryClient = new QueryClient();

/** Restore scroll position on route change so each page starts at the masthead. */
const ScrollToTop = () => {
  const location = useLocation();
  useEffect(() => {
    window.scrollTo({ top: 0 });
  }, [location.pathname]);
  return null;
};

const AppRoutes = () => (
  <Routes>
    <Route path="/" element={<Index />} />
    <Route path="/ask" element={<AskPage />} />
    <Route path="/corpus" element={<CorpusPage />} />
    <Route path="/evaluate" element={<EvaluatePage />} />
    <Route path="/readme" element={<ReadmePage />} />
    {/* <Route path="/blog/*" element={<BlogRoutes />} /> */}
    <Route path="/auth/callback" element={<AuthCallback />} />
    <Route path="/auth/error" element={<AuthError />} />
    {/* MODULE_ROUTES_START */}
    {/* MODULE_ROUTES_END */}
  </Routes>
);

const AppShell = () => (
  <div className="min-h-screen bg-[#FBFAF7]">
    <AppHeader />
    <ScopeRibbon />
    <ScrollToTop />
    <AppRoutes />
    <footer className="border-t border-[#DCD7CC] bg-[#F4F1EA]">
      <div className="mx-auto max-w-[1200px] px-6 py-6 text-[13px] leading-relaxed text-[#4A5468] md:px-10">
        <p>
          Curriculum Compass is a student project built for AILT9019 AI Literacy II. It reads only from a fixed
          corpus of handbook sources and provides information, not advice.
        </p>
        <p className="mt-1">
          Verify all requirements with your official faculty handbook, the HKU Student Information System
          (SIS), or your faculty office before planning courses.
        </p>
      </div>
    </footer>
  </div>
);

const App = () => (
  <QueryClientProvider client={queryClient}>
    {/* MODULE_PROVIDERS_START */}
    {/* MODULE_PROVIDERS_END */}
    <TooltipProvider>
      <Toaster />
      <BrowserRouter>
        <AppShell />
      </BrowserRouter>
    </TooltipProvider>
    {/* MODULE_PROVIDERS_CLOSE */}
  </QueryClientProvider>
);

export default App;
export { AppRoutes };
