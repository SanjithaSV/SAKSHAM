/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        indigoDeep: {
          DEFAULT: '#1E2640',
          50: '#F2F4F9',
          100: '#E3E7F2',
          600: '#2A3558',
          700: '#232C4A',
          800: '#1E2640',
          900: '#151B2E',
        },
        tealMuted: {
          DEFAULT: '#28726E',
          50: '#EFF7F6',
          100: '#D8ECEB',
          600: '#28726E',
          700: '#1F5A57',
        },
        goldWarm: {
          DEFAULT: '#C5913A',
          50: '#FBF6EC',
          100: '#F5E8CD',
          600: '#B5812B',
        },
        lavenderSoft: {
          DEFAULT: '#EAE7F6',
          100: '#F3F1FA',
          300: '#D3CDEC',
        },
        canvasWarm: '#FAF8F5',
        surfaceWarm: '#FFFFFF',
        charcoal: {
          DEFAULT: '#1F242D',
          muted: '#535B68',
        },
      },
      fontFamily: {
        sans: ['Manrope', 'Inter', 'system-ui', '-apple-system', 'sans-serif'],
      },
      boxShadow: {
        card: '0 1px 3px 0 rgba(30, 38, 64, 0.06), 0 1px 2px -1px rgba(30, 38, 64, 0.04)',
        elevated: '0 8px 24px -4px rgba(30, 38, 64, 0.09)',
      },
    },
  },
  plugins: [],
};
