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
      keyframes: {
        reveal: {
          '0%': { transform: 'translateY(0)' },
          '100%': { transform: 'translateY(-100%)' },
        },
        'blob': {
                  '0%': { transform: 'translate(0px, 0px) scale(1)' },
                  '33%': { transform: 'translate(30px, -50px) scale(1.1)' },
                  '66%': { transform: 'translate(-20px, 20px) scale(0.9)' },
                  '100%': { transform: 'translate(0px, 0px) scale(1)' },
                }
      },
      animation: {
        reveal: 'reveal .2s ease forwards',
        'blob': 'blob 7s infinite',
      },
    },
  },
  plugins: [
    function ({ addComponents }) {
      addComponents({
        '.btn-primary': {
          '@apply rounded-lg bg-blue-600 px-4 py-2 h-10 text-sm font-semibold font-display text-white shadow-sm hover:bg-blue-500 focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 dark:focus:ring-offset-gray-800':
            {},
        },
        '.btn-secondary': {
          '@apply rounded-lg border border-gray-200 dark:border-gray-700 px-4 py-2 h-10 text-sm font-semibold font-display text-gray-900 dark:text-white hover:bg-gray-50 dark:hover:bg-gray-800 focus:outline-none focus:ring-2 focus:ring-gray-400 focus:ring-offset-2 dark:focus:ring-offset-gray-800':
            {},
        },
        '.input': {
          '@apply w-full px-3 py-2 border border-gray-200 dark:border-gray-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-800 text-gray-900 dark:text-white':
            {},
        },
        '.textarea': {
          '@apply w-full px-3 py-2 border border-gray-200 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-800 text-gray-900 dark:text-white':
            {},
        },
        '.heading-1': {
          '@apply text-3xl font-extrabold text-gray-900 dark:text-white font-display leading-extra-tight tracking-extra-tight':
            {},
        },
        '.heading-2': {
          '@apply text-2xl font-semibold text-gray-700 dark:text-gray-300 font-display':
            {},
        },
        '.heading-3': {
          '@apply text-xl font-semibold text-gray-900 dark:text-white mb-6': {},
        },
        '.text-body': {
          '@apply text-gray-600 dark:text-gray-400 font-sans leading-relaxed':
            {},
        },
        '.text-muted': {
          '@apply text-gray-500 dark:text-gray-400': {},
        },
        '.card': {
          '@apply bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6':
            {},
        },
        '.badge': {
          '@apply px-2 py-1 text-xs rounded-full': {},
        },
        '.link': {
          '@apply text-primary hover:text-primary/80': {},
        },
      });
    },
  ],
};
