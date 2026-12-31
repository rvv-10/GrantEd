import type { RouteObject } from 'react-router'
import { ErrorPage } from './components/ErrorPage'
import { FirstLoad } from './components/FirstLoad'
import { Layout } from './components/Layout'
import { Sheet } from './components/Sheet'
import { AssessmentPage } from './features/assessment/AssessmentPage'
import { loadAssessment } from './features/assessment/restore'
import { ResultsPage } from './features/results/ResultsPage'
import { SchemePage } from './features/schemes/SchemePage'
import { SchemesPage } from './features/schemes/SchemesPage'
import { HomePage } from './pages/HomePage'
import { HowItWorksPage } from './pages/HowItWorksPage'
import { NotFoundPage } from './pages/NotFoundPage'
import { PrivacyPage } from './pages/PrivacyPage'
import { listSchemes, readReview, readScheme } from './services/api'

/**
 * Which page each address shows. A `loader` runs before its page does, so a page never has to deal
 * with "no data yet". If a loader or a page fails, the nearest `ErrorBoundary` is shown instead.
 */
export const routes: RouteObject[] = [
  {
    Component: Layout,
    ErrorBoundary: ErrorPage, // only if the layout itself breaks
    children: [
      {
        // No address of its own: this keeps the header and footer around loading and error pages.
        ErrorBoundary: ErrorPage,
        HydrateFallback: FirstLoad,
        children: [
          {
            path: '/',
            // The home page is worth showing without the schemes, so it waits 3 seconds at most.
            loader: ({ request }) =>
              listSchemes(AbortSignal.any([request.signal, AbortSignal.timeout(3_000)])).catch(
                () => [],
              ),
            Component: HomePage,
          },
          { path: '/how-it-works', Component: HowItWorksPage },
          { path: '/privacy', Component: PrivacyPage },
          {
            path: '/assessment',
            loader: ({ request }) => loadAssessment(request.signal),
            shouldRevalidate: () => false, // each answer brings the next questions with it
            Component: AssessmentPage,
          },
          {
            path: '/schemes',
            loader: ({ request }) => listSchemes(request.signal),
            // Choosing a type changes the address, but not the schemes.
            shouldRevalidate: ({ currentUrl, nextUrl }) => currentUrl.pathname !== nextUrl.pathname,
            Component: SchemesPage,
          },
          {
            path: '/schemes/:id',
            loader: ({ params, request }) => readScheme(params.id ?? '', request.signal),
            Component: SchemePage,
          },
          { path: '/results', Component: ResultsPage }, // the assessment has already fetched them
          {
            Component: Sheet, // one plain panel. Only the owner sees it
            children: [
              {
                path: '/admin',
                loader: ({ request }) => readReview(request.signal),
                // Downloaded only when it's opened, so a student never fetches it.
                lazy: async () => {
                  const { ReviewPage } = await import('./features/review/ReviewPage')
                  return { Component: ReviewPage }
                },
              },
            ],
          },
          { path: '*', Component: NotFoundPage },
        ],
      },
    ],
  },
]
