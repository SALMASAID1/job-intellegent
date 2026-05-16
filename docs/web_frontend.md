# React Web Frontend (`web/`)

The web frontend is a dynamic, highly-styled Single Page Application (SPA) driven by **React 18** and **Vite**, using **TailwindCSS** for UI components.

## Core Responsibilities
- Serve the "Job-Intelligent" interface consisting of Auth Flows, Dashboard Overviews, Profile Management, and Detailed Job Searching segments.
- Enforce gating workflows: ensuring the user is verified, or gracefully adapting application flow if adopting a Fast-Track Guest role.
- Handle massive complex transitions, shimmer effects, and rendering parsed JSON outputs elegantly.

---

## Directory Structure & Component Mapping

### 1. `/pages`
Container nodes representing full app routing screens.
- `App.jsx`: The top-level router that swaps between Auth, Search, Dashboard, and Profile phases dynamically using `AnimatePresence`.
- `AuthPage.jsx`: Combined authentication page. Handles standard JWT credentials *and* pure Guest CV processing.
- `DashboardPage.jsx`: The overview control hub. Manages fetching recommended jobs dynamically against the active profile.
- `JobSearchPage.jsx`: Deep exploration list of current market options compared to user skills natively.
- `ProfilePage.jsx`: Detail readout on the users actively parsed AI intelligence index.

### 2. `/components`
Re-usable UI elements composing the pages.
- `ProfileCard.jsx`: Central user identity card that allows the crucial `resume/parse` file upload trigger logic.
- `JobCard.jsx`: Standardized output for job data. Connects to `geminiService.js` to render contextual insight reasons on why a job is recommended.
- `/UI`: Micro-components (Buttons, Cards, Badges) conforming strictly to modern high-end presentation tokens.

### 3. `/services`
Frontend logic interacting physically with external logic.
- `geminiService.js`: An elegant local API wrapper allowing the frontend to generate AI-curated "Reasoning" contexts natively off loaded browser processes rather than overwhelming the backend directly for visual micro-tasks.

### 4. `/contexts`
Global React application state environments.
- `ThemeContext.jsx`: Handles Dark mode and Light mode environment toggling using Tailwind `class` injection strategies safely.

## Connecting to Backend API
The Frontend relies entirely on `fetch()` calls to `http://localhost:8000/api/v1/` standardizing the payload shapes to the Pydantic schemas dictated in `api/schemas/models.py`. 
Any changes in frontend communication logic must be synchronized tightly with the `.env` API\_BASE\_URL variables.
