/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        // Restrained enterprise palette: warm neutrals, forest green, muted amber/orange
        canvas: '#f6f5f1',
        surface: '#ffffff',
        sidebar: '#1f2a24',
        'sidebar-hover': '#2b3a32',
        border: '#e2dfd7',
        ink: '#1f2421',
        muted: '#5f6660',
        brand: {
          50: '#eef6f1',
          100: '#d5e9dd',
          200: '#aed4bd',
          500: '#2d6a4f',
          600: '#245740',
          700: '#1b4332',
        },
        amber: {
          50: '#fdf6ec',
          100: '#f8e6cc',
          500: '#c87d28',
          600: '#a8651c',
          700: '#844e14',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
