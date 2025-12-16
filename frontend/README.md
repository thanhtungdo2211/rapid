# RAPID Frontend

Modern React + TypeScript frontend for the RAPID visual learning system.

## Features

- 🎨 **Modern UI** - Built with React 18, TypeScript, and Tailwind CSS
- 📊 **Visual Concept Management** - Create and define concepts with positive/negative examples
- 🎯 **Object Detection** - Upload images and detect objects using trained concepts
- 🖼️ **Interactive Canvas** - Segment objects using SAM (Segment Anything Model)
- 📡 **API Integration** - Fully integrated with FastAPI backend
- 🔄 **State Management** - Zustand for lightweight, efficient state
- 🚀 **Fast Development** - Vite for instant HMR and optimized builds

## Tech Stack

- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **Data Fetching**: TanStack Query (React Query)
- **Routing**: React Router v6
- **Canvas**: React Konva
- **HTTP Client**: Axios
- **Icons**: Lucide React

## Project Structure

```
frontend/
├── src/
│   ├── api/              # API client and functions
│   ├── components/       # React components
│   │   ├── canvas/       # Canvas components (SAM, BBox, Detection)
│   │   ├── concepts/     # Concept management components
│   │   └── detection/    # Detection components
│   ├── pages/            # Page components
│   ├── store/            # Zustand stores
│   ├── types/            # TypeScript type definitions
│   ├── utils/            # Utility functions
│   ├── styles/           # Global styles
│   ├── App.tsx           # Main app component
│   └── main.tsx          # Entry point
├── public/               # Static assets
├── index.html            # HTML template
├── package.json          # Dependencies
├── tsconfig.json         # TypeScript config
├── vite.config.ts        # Vite config
└── tailwind.config.js    # Tailwind config
```

## Installation

```bash
cd frontend

# Install dependencies
npm install

# Or with yarn
yarn install

# Or with pnpm
pnpm install
```

## Development

```bash
# Start development server
npm run dev

# The app will be available at http://localhost:3000
```

## Configuration

Create a `.env` file (copy from `.env.example`):

```env
VITE_API_URL=http://localhost:8000
```

## Building for Production

```bash
# Build
npm run build

# Preview production build
npm run preview
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint
- `npm run format` - Format code with Prettier
- `npm run type-check` - Run TypeScript type checking

## Usage

### 1. Define Concepts

1. Navigate to the **Concepts** page
2. Click "Add Concept" to create a new visual concept
3. Select the concept from the list
4. Upload images and click on objects to add positive/negative examples

### 2. Detect Objects

1. Navigate to the **Detection** page
2. Upload an image
3. The system will automatically detect objects based on your defined concepts
4. Click on false positives to provide negative feedback

## API Integration

The frontend connects to the RAPID FastAPI backend at `http://localhost:8000/api/v1`.

API endpoints used:
- `GET /concepts` - Fetch all concepts
- `POST /concepts` - Create new concept
- `POST /concepts/{id}/examples` - Add examples
- `POST /detect` - Detect objects in image
- `POST /embed` - Extract embeddings

## Development Tips

### Type Safety

All API responses and component props are fully typed. The TypeScript compiler will catch most errors at compile time.

### State Management

- **Zustand stores** for global state (concepts, UI state)
- **React Query** for server state (API data fetching and caching)
- **Local state** (useState) for component-specific state

### Adding New Components

1. Create component in appropriate directory under `src/components/`
2. Add TypeScript types in `src/types/`
3. Export from `index.ts` in the directory
4. Import and use in pages

### Styling

Use Tailwind utility classes for styling. Custom styles can be added to `src/styles/globals.css`.

## Troubleshooting

### CORS Issues

If you encounter CORS errors, ensure the backend API has CORS properly configured for `http://localhost:3000`.

### Build Errors

Run `npm run type-check` to see TypeScript errors before building.

### API Connection

Verify the backend is running at `http://localhost:8000` and check the `.env` file.

## Browser Support

- Chrome (recommended)
- Firefox
- Safari
- Edge

## License

MIT
