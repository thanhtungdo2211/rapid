# RAPID Frontend - Quick Start Guide

## 🚀 Setup Instructions

### Prerequisites

- Node.js 18+ and npm (or yarn/pnpm)
- RAPID backend running at `http://localhost:8000`

### Step 1: Install Dependencies

```bash
cd frontend
npm install
```

This will install all required packages:
- React & TypeScript
- Vite (build tool)
- TailwindCSS (styling)
- React Query (data fetching)
- Zustand (state management)
- React Konva (canvas)
- Axios (HTTP client)

### Step 2: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit if needed (defaults to http://localhost:8000)
nano .env
```

### Step 3: Start Development Server

```bash
npm run dev
```

The application will be available at: **http://localhost:3000**

## 📁 Project Structure

```
frontend/
├── src/
│   ├── api/                    # API client & functions
│   │   ├── client.ts           # Axios configuration
│   │   ├── concepts.ts         # Concept API calls
│   │   ├── detection.ts        # Detection API calls
│   │   └── health.ts           # Health check
│   ├── components/
│   │   ├── canvas/             # Canvas components
│   │   │   ├── SAMMaskCanvas.tsx         # SAM segmentation
│   │   │   ├── BoundingBoxCanvas.tsx     # Draw bounding boxes
│   │   │   └── DetectionCanvas.tsx       # Display detections
│   │   ├── concepts/           # Concept management
│   │   │   ├── ConceptCard.tsx
│   │   │   ├── ConceptList.tsx
│   │   │   └── ConceptDefinitionPanel.tsx
│   │   ├── Navigation.tsx      # Top navigation bar
│   │   └── Toast.tsx           # Notification toasts
│   ├── pages/
│   │   ├── HomePage.tsx        # Dashboard
│   │   ├── DefineConcepts.tsx  # Concept definition page
│   │   └── DetectionPage.tsx   # Object detection page
│   ├── store/
│   │   ├── conceptStore.ts     # Concept state
│   │   └── uiStore.ts          # UI state (toasts, etc)
│   ├── types/
│   │   └── index.ts            # TypeScript type definitions
│   ├── styles/
│   │   └── globals.css         # Global styles + Tailwind
│   ├── App.tsx                 # Main app component
│   └── main.tsx                # Entry point
├── public/                     # Static assets
├── index.html                  # HTML template
├── package.json                # Dependencies
├── tsconfig.json               # TypeScript config
├── vite.config.ts              # Vite config
├── tailwind.config.js          # Tailwind config
└── README.md                   # Documentation
```

## 🎯 Features

### 1. Define Concepts Page (`/concepts`)

**Purpose**: Create and train visual concepts

**How to use**:
1. Click "Add Concept" button
2. Enter concept name and optional description
3. Select a concept from the list
4. Upload an image containing the object
5. Choose "Positive" (this IS the concept) or "Negative" (this is NOT)
6. Click on the object to segment and extract its embedding
7. Repeat with multiple examples to improve accuracy

**Components**:
- `ConceptList` - Sidebar with all concepts
- `ConceptDefinitionPanel` - Main panel for adding examples
- `SAMMaskCanvas` - Interactive segmentation canvas

### 2. Detection Page (`/detection`)

**Purpose**: Test object detection on new images

**How to use**:
1. Upload an image
2. System automatically detects objects
3. View bounding boxes and labels
4. Click on false positives to provide feedback

**Components**:
- `DetectionCanvas` - Displays detection results
- File upload handler
- Results list

### 3. Home Page (`/`)

**Purpose**: Dashboard with system overview

**Features**:
- System health status
- Concept statistics
- Quick navigation links
- Getting started guide

## 🔧 Development Commands

```bash
# Development server with hot reload
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Type checking
npm run type-check

# Linting
npm run lint

# Code formatting
npm run format
```

## 🎨 Styling

This project uses **Tailwind CSS** for styling:

- Utility-first CSS framework
- Responsive design built-in
- Customizable theme in `tailwind.config.js`
- Global styles in `src/styles/globals.css`

**Example usage**:
```tsx
<div className="flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700">
  Button
</div>
```

## 📡 API Integration

### API Client Configuration

The API client is configured in `src/api/client.ts`:

```typescript
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';
```

### Available API Functions

**Concepts** (`src/api/concepts.ts`):
- `fetchConcepts()` - Get all concepts
- `getConcept(id)` - Get specific concept
- `createConcept(data)` - Create new concept
- `deleteConcept(id)` - Delete concept
- `addPositiveExample(id, embedding)` - Add positive example
- `addNegativeExample(id, embedding)` - Add negative example

**Detection** (`src/api/detection.ts`):
- `detectObjects(imageFile)` - Detect objects in image
- `extractEmbedding(imageFile, box?)` - Extract embedding
- `detectFrame(frameBlob)` - Detect in video frame

**Health** (`src/api/health.ts`):
- `checkHealth()` - Health check
- `getApiInfo()` - API information

### Using API Functions with React Query

```typescript
// In a component
const { data: concepts, isLoading } = useQuery({
  queryKey: ['concepts'],
  queryFn: fetchConcepts,
});

const createMutation = useMutation({
  mutationFn: createConcept,
  onSuccess: () => {
    queryClient.invalidateQueries({ queryKey: ['concepts'] });
  },
});
```

## 🗃️ State Management

### Zustand Stores

**Concept Store** (`conceptStore.ts`):
```typescript
const { selectedConcept, selectConcept, clearSelection } = useConceptStore();
```

**UI Store** (`uiStore.ts`):
```typescript
const { isLoading, error, success, setError, setSuccess } = useUIStore();
```

## 🎭 Component Examples

### Creating a New Component

```typescript
// src/components/MyComponent.tsx
import React from 'react';
import type { SomeType } from '@/types';

interface MyComponentProps {
  data: SomeType;
  onAction: () => void;
}

export function MyComponent({ data, onAction }: MyComponentProps) {
  return (
    <div className="p-4 border rounded">
      <h3>{data.name}</h3>
      <button onClick={onAction}>Click me</button>
    </div>
  );
}
```

### Using with API

```typescript
// In a page component
import { useQuery } from '@tanstack/react-query';
import { fetchSomeData } from '@/api';

export default function MyPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ['myData'],
    queryFn: fetchSomeData,
  });

  if (isLoading) return <div>Loading...</div>;
  if (error) return <div>Error: {error.message}</div>;

  return <div>{/* Render data */}</div>;
}
```

## 🐛 Troubleshooting

### Issue: CORS errors

**Solution**: Ensure backend CORS is configured to allow `http://localhost:3000`

### Issue: TypeScript errors

**Solution**: Run `npm run type-check` to see all errors

### Issue: API not connecting

**Solution**:
1. Check backend is running: `curl http://localhost:8000/health`
2. Verify `.env` file has correct API URL
3. Check browser console for errors

### Issue: Build fails

**Solution**:
1. Delete `node_modules` and reinstall: `rm -rf node_modules && npm install`
2. Clear cache: `rm -rf .vite`
3. Check for TypeScript errors

## 📦 Production Deployment

### Build

```bash
npm run build
```

This creates an optimized build in the `dist/` directory.

### Deploy

The `dist/` folder can be deployed to:
- Vercel
- Netlify
- AWS S3 + CloudFront
- Any static hosting service

### Environment Variables

Set `VITE_API_URL` to your production API URL.

## 🔐 Security Notes

- Never commit `.env` files
- Use environment variables for API URLs
- Implement proper authentication (tokens in `localStorage`)
- Sanitize user inputs

## 📚 Further Reading

- [React Documentation](https://react.dev/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Vite Guide](https://vitejs.dev/guide/)
- [TailwindCSS Docs](https://tailwindcss.com/docs)
- [TanStack Query Docs](https://tanstack.com/query/latest)
- [Zustand Docs](https://docs.pmnd.rs/zustand)

## 🤝 Contributing

1. Follow TypeScript strict mode
2. Use Tailwind for styling (avoid custom CSS)
3. Add proper type definitions
4. Write meaningful component names
5. Keep components small and focused

## 📝 TODO / Future Enhancements

- [ ] Add video review page
- [ ] Implement user authentication
- [ ] Add concept search/filter
- [ ] Export/import concepts
- [ ] Real-time detection streaming
- [ ] Concept visualization
- [ ] Performance metrics dashboard
- [ ] Dark mode support
