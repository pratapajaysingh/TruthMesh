/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // TruthMesh color palette
        warm: {
          50: '#F5F5F0',
          100: '#E8E8E0',
          200: '#D1D1C9',
        },
        forest: {
          500: '#263C34',
          600: '#1E3029',
          700: '#16241E',
        },
        charcoal: {
          500: '#202420',
          600: '#181B18',
        },
        surface: '#FFFFFF',
        border: '#BFC7BE',
        // Status colors
        success: {
          500: '#397A5E',
          600: '#2E634B',
        },
        warning: {
          500: '#956B24',
          600: '#7A561D',
        },
        error: {
          500: '#A74A40',
          600: '#8B3D34',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      spacing: {
        '18': '4.5rem',
        '88': '22rem',
      },
      borderRadius: {
        'xl': '0.75rem',
        '2xl': '1rem',
      },
    },
  },
  plugins: [],
}