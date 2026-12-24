import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AppShell } from '@/components/AppShell'
import { DeskShell } from '@/desk/DeskShell'
import { AnalysisPage } from '@/pages/AnalysisPage'
import { AskPage } from '@/pages/AskPage'
import { ComparePage } from '@/pages/ComparePage'
import { HomePage } from '@/pages/HomePage'
import { PracticePage } from '@/pages/PracticePage'
import { UploadPage } from '@/pages/UploadPage'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
})

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<DeskShell />}>
            <Route index element={<HomePage />} />
            <Route path="compare" element={<ComparePage />} />
            <Route path="ask" element={<AskPage />} />
            <Route path="practice" element={<PracticePage />} />
          </Route>
          <Route element={<AppShell />}>
            <Route path="upload" element={<UploadPage />} />
            <Route path="analyses/:analysisId" element={<AnalysisPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  )
}
