/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './src/**/*.{vue,js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        primary: '#2563eb',
        'background-light': '#ffffff',
        'background-dark': '#101922',
        accent: '#f8f9fa',
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
        display: ['Plus Jakarta Sans', 'sans-serif'],
        brand: ['Plus Jakarta Sans', 'sans-serif'],
      },
      lineHeight: {
        'extra-tight': '1.1',
      },
      letterSpacing: {
        'extra-tight': '-0.02em',
      },
      borderRadius: {
        DEFAULT: '0.25rem',
        lg: '0.5rem',
        xl: '0.75rem',
        full: '9999px',
      },
    },
  },
  plugins: [
    function ({ addComponents }) {
      addComponents({
        '.btn-primary': {
          '@apply rounded-full bg-blue-600 px-4 py-2 text-sm font-semibold font-display text-white shadow-sm hover:bg-blue-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600':
            {},
        },
        '.btn-secondary': {
          '@apply rounded-full border border-gray-300 dark:border-gray-700 px-4 py-2 text-sm font-semibold font-display text-gray-900 dark:text-white hover:bg-gray-50 dark:hover:bg-gray-800':
            {},
        },
      });
    },
  ],
};
