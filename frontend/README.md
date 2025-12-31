# RJB Boutique - Frontend

React + TypeScript frontend for the RJB Boutique Management System.

## Tech Stack

- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui (Radix UI)
- **State Management**: TanStack Query
- **Routing**: React Router v6
- **Forms**: React Hook Form + Zod
- **Charts**: Recharts
- **Icons**: Lucide React

## Setup

1. **Install dependencies**:
```bash
npm install
```

## Running the Dev Server

From the `frontend` directory:

```bash
npm run dev
```

The app will be available at: http://localhost:5173

## Build for Production

```bash
npm run build
```

Build output will be in the `dist/` directory.

## Project Structure

```
frontend/
├── src/
│   ├── pages/              # Page components
│   │   ├── Dashboard.tsx
│   │   ├── Orders.tsx
│   │   ├── CreateOrder.tsx
│   │   └── EditOrder.tsx
│   ├── components/         # Reusable components
│   │   ├── layout/         # Layout components
│   │   └── ui/             # shadcn/ui components
│   ├── services/           # API service layer
│   │   └── api.ts
│   ├── hooks/              # Custom React hooks
│   ├── lib/                # Utilities
│   └── assets/             # Static assets
├── public/                 # Public static files
├── index.html              # Entry HTML
├── vite.config.ts          # Vite configuration
├── tailwind.config.ts      # Tailwind configuration
└── package.json            # Dependencies
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## Environment Variables

Create a `.env` file if you need to override the API URL:

```
VITE_API_URL=http://localhost:8000
```
