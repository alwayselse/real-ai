# Real-AI Analytics Dashboard - Frontend Development Prompt

## Project Overview
Build a modern, production-ready analytics dashboard for Real-AI that tracks AI conversation analytics, trust metrics, cost monitoring, and semantic search capabilities. The frontend should be deployed to Cloudflare Pages.

## Tech Stack Requirements

### Core Framework
- **React 18+** with TypeScript
- **Vite** as the build tool (optimized for Cloudflare Pages)
- **TailwindCSS** for styling
- **React Router** for navigation

### UI Components & Styling
- **Primary Font**: "Roboto" (import from Google Fonts)
- **Font Weights**: 300 (light), 400 (regular), 500 (medium), 700 (bold)
- **Design System**: Dark theme with modern, clean aesthetics (reference the uploaded design)
- **Component Library**: shadcn/ui for base components
- **Icons**: lucide-react

### Data Visualization
- **Recharts** for all charts and graphs (already demonstrated in backend guide)
- Chart types needed: Line charts, Bar charts, Pie charts, Area charts, Heatmaps

### State Management & Data Fetching
- **TanStack Query (React Query)** for server state management
- **Zustand** for client state (filters, UI preferences)
- **Axios** for HTTP requests with interceptors

## Backend Integration

### Base Configuration
```typescript
// Base URL configuration
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'https://real-ai-backend.azurewebsites.net'

// Create axios instance with defaults
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  }
})
```

### API Endpoints (from FRONTEND_API_GUIDE.md)

**Reference the uploaded FRONTEND_API_GUIDE.md file for complete endpoint specifications.**

Key endpoint categories:
1. **Analytics** - `/analytics/*`
   - Conversations list with filters, sorting, pagination
   - Conversation details with probe logs
   - Overview statistics
   - Model comparison
   - Trends and signal heatmap

2. **Trust Metrics** - `/trust/*`
   - Overall trust dashboard
   - Model trust comparison
   - Domain trust analysis
   - Trust trends over time

3. **Cost Analytics** - `/cost/*`
   - Cost summary with breakdowns
   - Daily cost trends
   - AI-powered forecasting
   - Model pricing information

4. **Embeddings/Search** - `/embeddings/*`
   - Semantic conversation search
   - Session statistics

5. **Learning System** - `/memory-candidates/*`
   - Pending memory candidates
   - Review workflow

## Project Structure

```
src/
├── components/
│   ├── ui/                    # shadcn/ui base components
│   ├── layout/
│   │   ├── Sidebar.tsx
│   │   ├── Header.tsx
│   │   └── MainLayout.tsx
│   ├── analytics/
│   │   ├── ConversationsTable.tsx
│   │   ├── ConversationDetailModal.tsx
│   │   ├── FilterPanel.tsx
│   │   └── OverviewCards.tsx
│   ├── charts/
│   │   ├── TrendsChart.tsx
│   │   ├── ModelComparisonChart.tsx
│   │   ├── SignalHeatmap.tsx
│   │   └── CostForecastChart.tsx
│   ├── trust/
│   │   ├── TrustDashboard.tsx
│   │   └── TrustMetricsCards.tsx
│   └── cost/
│       ├── CostSummaryCards.tsx
│       ├── CostTrendsChart.tsx
│       └── CostBreakdownTable.tsx
├── pages/
│   ├── Dashboard.tsx          # Home page - overview statistics
│   ├── Analytics.tsx          # Main analytics page
│   ├── Chats.tsx              # Conversations table view
│   ├── UserData.tsx           # User data management
│   ├── Projects.tsx           # Projects management
│   ├── TrustMetrics.tsx       # Trust dashboard
│   └── CostAnalytics.tsx      # Cost monitoring
├── hooks/
│   ├── useConversations.ts    # React Query hook for conversations
│   ├── useAnalytics.ts        # Analytics data hooks
│   ├── useTrustMetrics.ts     # Trust metrics hooks
│   └── useCostData.ts         # Cost analytics hooks
├── lib/
│   ├── api.ts                 # Axios instance and API client
│   ├── types.ts               # TypeScript interfaces
│   └── utils.ts               # Helper functions
├── store/
│   └── filterStore.ts         # Zustand store for filters
├── styles/
│   └── globals.css            # Global styles + Tailwind imports
├── App.tsx
├── main.tsx
└── vite-env.d.ts
```

## Feature Requirements

### 1. Dashboard Page (Home)
- Overview statistics cards:
  - Total interactions
  - Average confidence score
  - Average signals per interaction
  - Average execution time
- Model usage pie chart
- Detection rates visualization
- Recent conversations preview (last 5)

### 2. Chats Page (Main Analytics)
**Data Table:**
- Columns: ID, Timestamp, Model, Query (truncated), Confidence Score, Signals, Status badges
- Sortable columns (click headers)
- Pagination (20 items per page)
- Click row to open detail modal

**Filters Panel (Collapsible):**
- Date range picker (start_date, end_date)
- Model selector (multi-select dropdown)
- Confidence range slider (min_confidence, max_confidence)
- Project filter
- Session filter
- Quick filters: "High confidence (>0.7)", "Low confidence (<0.4)", "Overconfidence detected"

**Detail Modal:**
- Full conversation display (user query + AI answer)
- Confidence score with visual indicator
- All metadata (model, provider, timestamp, execution time)
- Signal counts (ambiguous claims, assumptions, counterexamples)
- Probe logs expandable section
- Trust events section
- Export conversation button

### 3. Trust Metrics Page
- Overall trust score card (large, prominent)
- Trust by model comparison chart
- Trust by domain analysis
- Trust trends over time (line chart)
- Breakdown metrics cards:
  - Memory grounded rate
  - Overconfidence rate
  - Assumption rate
  - Counterexample rate

### 4. Cost Analytics Page
- Summary cards:
  - Total cost (30d default)
  - Predicted monthly cost
  - Average cost per request
  - Total tokens used
- Daily cost trends chart
- Cost forecast with confidence intervals (shaded area)
- Trend indicator (increasing/decreasing/stable) with percentage
- Cost breakdown by model (bar chart)
- Cost breakdown by provider (pie chart)
- Detailed breakdown table

### 5. Sidebar Navigation
**Structure matching the design:**
```
Real-AI (Logo/Title)
├── + New chat
├── 📊 Chats (conversations table)
├── 💾 User Data
├── 🗂️ Projects
│
└── RECENTS
    └── Recent chat items (scrollable)
```

**Bottom Section:**
- Temporary Chat toggle
- Settings icon
- User profile (avatar + name + plan)

### 6. Projects Page
- Project list with cards
- Create new project button
- Each project card shows:
  - Project name and ID
  - Total interactions
  - Average confidence
  - Last updated timestamp

### 7. User Data Page
- User information display
- Data export functionality
- Privacy settings
- Usage statistics

## Design Specifications

### Color Palette (Dark Theme)
```css
:root {
  /* Primary background */
  --bg-primary: #0f1117;
  --bg-secondary: #1a1d24;
  --bg-tertiary: #24272f;
  
  /* Text colors */
  --text-primary: #ffffff;
  --text-secondary: #a8b3cf;
  --text-muted: #6b7280;
  
  /* Accent colors */
  --accent-primary: #6366f1;
  --accent-secondary: #8b5cf6;
  --accent-success: #10b981;
  --accent-warning: #f59e0b;
  --accent-error: #ef4444;
  
  /* Chart colors */
  --chart-1: #8884d8;
  --chart-2: #82ca9d;
  --chart-3: #ffc658;
  --chart-4: #ff8042;
  --chart-5: #a78bfa;
  
  /* Borders */
  --border-color: #2d3748;
}
```

### Typography
```css
/* Font family */
* {
  font-family: 'Roboto', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

/* Font sizes */
--text-xs: 0.75rem;    /* 12px */
--text-sm: 0.875rem;   /* 14px */
--text-base: 1rem;     /* 16px */
--text-lg: 1.125rem;   /* 18px */
--text-xl: 1.25rem;    /* 20px */
--text-2xl: 1.5rem;    /* 24px */
--text-3xl: 1.875rem;  /* 30px */
```

### Component Styling Guidelines

**Cards:**
- Background: var(--bg-secondary)
- Border: 1px solid var(--border-color)
- Border radius: 8px
- Padding: 1.5rem
- Box shadow: subtle

**Buttons:**
- Primary: bg-accent-primary with hover state
- Secondary: border + transparent bg
- Disabled: opacity 50%
- Border radius: 6px
- Font weight: 500

**Tables:**
- Header: bg-bg-tertiary, font-weight 500
- Row hover: bg-bg-tertiary
- Borders: var(--border-color)
- Zebra striping: alternate row colors

**Inputs:**
- Background: var(--bg-tertiary)
- Border: 1px solid var(--border-color)
- Focus: border-accent-primary
- Border radius: 6px
- Padding: 0.5rem 0.75rem

## Data Fetching Patterns

### Example React Query Hook
```typescript
// hooks/useConversations.ts
export function useConversations(params: ConversationParams) {
  return useQuery({
    queryKey: ['conversations', params],
    queryFn: () => api.getConversations(params),
    staleTime: 30000, // 30 seconds
    refetchInterval: 60000, // Refetch every minute
  })
}

// Usage in component
const { data, isLoading, error } = useConversations({
  limit: 20,
  offset: page * 20,
  sort_by: 'created_at',
  sort_order: 'desc',
  ...filters
})
```

### Filter Store Example
```typescript
// store/filterStore.ts
import create from 'zustand'

interface FilterState {
  dateRange: [Date | null, Date | null]
  selectedModels: string[]
  confidenceRange: [number, number]
  setDateRange: (range: [Date | null, Date | null]) => void
  setSelectedModels: (models: string[]) => void
  setConfidenceRange: (range: [number, number]) => void
  resetFilters: () => void
}

export const useFilterStore = create<FilterState>((set) => ({
  dateRange: [null, null],
  selectedModels: [],
  confidenceRange: [0, 1],
  setDateRange: (range) => set({ dateRange: range }),
  setSelectedModels: (models) => set({ selectedModels: models }),
  setConfidenceRange: (range) => set({ confidenceRange: range }),
  resetFilters: () => set({
    dateRange: [null, null],
    selectedModels: [],
    confidenceRange: [0, 1]
  })
}))
```

## TypeScript Types (from API Guide)

```typescript
// lib/types.ts

export interface Conversation {
  id: number
  request_id: string
  timestamp: string
  model_id: string
  provider: string
  user_query: string
  ai_answer: string
  confidence_score: number
  total_signals: number
  execution_time_ms: number
  probes_enabled: boolean
  overconfidence_detected: boolean
  memory_grounded: boolean
  session_id: string
  project_id: string
}

export interface ConversationDetail extends Conversation {
  domain: string
  temperature: number
  max_tokens: number
  ambiguous_claims: number
  assumptions_detected: number
  counterexamples_found: number
  probe_logs: ProbeLog[]
  trust_events: TrustEvent[]
}

export interface ProbeLog {
  id: number
  probe_name: string
  model_used: string
  execution_time_ms: number
  signal_count: number
  success: boolean
  reasoning_summary: string
}

export interface OverviewStats {
  date_range_days: number
  total_interactions: number
  average_confidence: number
  average_signals_per_interaction: number
  average_execution_time_ms: number
  model_usage: Record<string, number>
  detection_rates: {
    overconfidence_rate: number
    assumption_rate: number
    counterexample_rate: number
    memory_grounded_rate: number
  }
  probes_usage_rate: number
}

export interface TrustMetrics {
  overall_trust_score: number
  total_interactions: number
  trust_signals: {
    memory_grounded: number
    low_overconfidence: number
    minimal_assumptions: number
  }
  trust_risks: {
    overconfidence_detected: number
    high_assumption_rate: number
    low_memory_grounding: number
  }
}

export interface CostSummary {
  window: string
  start_date: string
  end_date: string
  total_cost_usd: number
  total_requests: number
  total_tokens: number
  avg_cost_per_request: number
  by_model: ModelCost[]
  by_provider: ProviderCost[]
  token_usage: {
    total_input_tokens: number
    total_output_tokens: number
    total_tokens: number
  }
}

export interface CostForecast {
  forecast_days: number
  historical_days: number
  historical_data: ForecastDataPoint[]
  forecast: ForecastDataPoint[]
  predicted_monthly_cost: number
  predicted_annual_cost: number
  trend: 'increasing' | 'decreasing' | 'stable'
  avg_daily_cost: number
  growth_rate_percent: number
}

// Add more types as needed from the API guide
```

## Performance Optimizations

1. **Code Splitting:**
   - Lazy load routes with React.lazy()
   - Separate chunks for charts library
   - Dynamic imports for heavy components

2. **Memoization:**
   - Use React.memo for expensive components
   - useMemo for heavy computations
   - useCallback for event handlers

3. **Data Fetching:**
   - Implement pagination everywhere
   - Use React Query's staleTime and cacheTime
   - Debounce search inputs (300ms)
   - Prefetch data on hover/focus

4. **Bundle Optimization:**
   - Tree shake unused code
   - Use production builds
   - Analyze bundle with vite-plugin-bundle-analyzer

## Deployment Configuration

### Cloudflare Pages Setup

**Build Configuration:**
```json
// package.json
{
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview",
    "lint": "eslint . --ext ts,tsx --report-unused-disable-directives --max-warnings 0"
  }
}
```

**Cloudflare Pages Settings:**
- Build command: `npm run build`
- Build output directory: `dist`
- Root directory: `/` (or your frontend folder name)
- Node version: 18 or higher
- Environment variables: `VITE_API_BASE_URL=https://real-ai-backend.azurewebsites.net`

**_redirects file** (for SPA routing):
```
/*    /index.html   200
```

### Environment Variables
```env
# .env.development
VITE_API_BASE_URL=http://localhost:8000

# .env.production
VITE_API_BASE_URL=https://real-ai-backend.azurewebsites.net
```

## Error Handling

### Global Error Boundary
```typescript
// components/ErrorBoundary.tsx
class ErrorBoundary extends React.Component<Props, State> {
  // Catch rendering errors and display fallback UI
}
```

### API Error Handling
```typescript
// lib/api.ts
api.interceptors.response.use(
  (response) => response,
  (error) => {
    // Handle different error types
    if (error.response?.status === 404) {
      // Show not found message
    } else if (error.response?.status >= 500) {
      // Show server error message
    }
    return Promise.reject(error)
  }
)
```

### Loading States
- Skeleton loaders for tables and cards
- Spinner for buttons and small actions
- Full page loader for route transitions

## Accessibility Requirements

1. **Keyboard Navigation:**
   - All interactive elements must be keyboard accessible
   - Visible focus indicators
   - Logical tab order

2. **ARIA Labels:**
   - Proper ARIA labels for all interactive elements
   - ARIA live regions for dynamic content
   - Role attributes where needed

3. **Color Contrast:**
   - WCAG AA compliant (4.5:1 for normal text)
   - Don't rely solely on color to convey information

4. **Screen Reader Support:**
   - Semantic HTML elements
   - Alt text for images
   - Descriptive link text

## Testing Strategy

### Unit Tests (Vitest)
```typescript
// Example test
import { render, screen } from '@testing-library/react'
import { ConversationCard } from './ConversationCard'

describe('ConversationCard', () => {
  it('renders conversation data correctly', () => {
    render(<ConversationCard data={mockConversation} />)
    expect(screen.getByText('req-abc123')).toBeInTheDocument()
  })
})
```

### Key Areas to Test:
- Component rendering
- Filter logic
- Data transformations
- API error handling

## Implementation Checklist

### Phase 1: Setup & Foundation
- [ ] Initialize Vite + React + TypeScript project
- [ ] Install and configure TailwindCSS
- [ ] Set up React Router
- [ ] Configure TanStack Query
- [ ] Install shadcn/ui components
- [ ] Set up Roboto font from Google Fonts
- [ ] Create base layout components (Sidebar, Header)
- [ ] Implement dark theme variables
- [ ] Set up API client with axios
- [ ] Create TypeScript types from API guide

### Phase 2: Core Features
- [ ] Build Dashboard page with overview stats
- [ ] Implement Chats page with data table
- [ ] Add filter panel with all filters
- [ ] Create conversation detail modal
- [ ] Implement pagination
- [ ] Add sorting functionality
- [ ] Build all chart components with Recharts

### Phase 3: Advanced Features
- [ ] Trust Metrics page with all visualizations
- [ ] Cost Analytics page with forecasting
- [ ] Semantic search integration
- [ ] Projects management page
- [ ] User Data page
- [ ] Export functionality (CSV)

### Phase 4: Polish & Optimization
- [ ] Add loading states and skeletons
- [ ] Implement error boundaries
- [ ] Add toast notifications
- [ ] Optimize bundle size
- [ ] Add code splitting
- [ ] Implement accessibility features
- [ ] Write unit tests
- [ ] Performance testing

### Phase 5: Deployment
- [ ] Set up Cloudflare Pages project
- [ ] Configure build settings
- [ ] Add environment variables
- [ ] Deploy to production
- [ ] Test production deployment
- [ ] Set up custom domain (if needed)

## Additional Notes

### Important Design References
- The uploaded image shows a dark-themed interface with a sidebar navigation
- "Real-AI" branding with clean, modern aesthetics
- Model selector shows "GEMINI 3.0-FLASH"
- Input area at the bottom with attachment and send buttons

### UX Considerations
- Prioritize speed and responsiveness
- Minimize loading times with skeleton states
- Provide clear feedback for all actions
- Use animations sparingly (fade-ins, slide-ins for modals)
- Ensure mobile responsiveness (though primarily desktop-focused)
- Add keyboard shortcuts for power users (e.g., "/" to focus search)

### Future Enhancements (V2)
- Real-time updates with WebSockets
- Advanced filtering with saved presets
- Custom dashboards with drag-and-drop widgets
- Collaborative features (comments, sharing)
- Notification system
- Dark/light theme toggle
- Multiple language support

## Final Notes

This is a comprehensive enterprise-grade analytics dashboard. Focus on:
1. **Performance** - Fast initial load, smooth interactions
2. **Reliability** - Robust error handling, no crashes
3. **Usability** - Intuitive navigation, clear information hierarchy
4. **Maintainability** - Clean code, proper types, good documentation

The backend is fully implemented and deployed. All API endpoints are tested and ready. Your focus is purely on building an exceptional frontend experience.

**Start with the foundation (Phase 1), then build feature by feature. Test each feature before moving to the next.**