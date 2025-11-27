/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './src/**/*.{vue,js,ts,jsx,tsx}', './public/index.html'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        primary: '#2563eb',
        'background-light': '#ffffff',
        'background-dark': '#1a1a1a',
        accent: '#f9f9f9',
        gray: {
          50: '#fafafa',
          100: '#f0f0f0',
          200: '#ebebeb',
          300: '#dadada',
          400: '#bcbcbc',
          500: '#9e9e9e',
          600: '#6f6f6f',
          700: '#4b4b4b',
          800: '#2e2e2e',
          900: '#1a1a1a',
        },
        white: '#ffffff',
        black: '#111111',
      },
      fontFamily: {
        sans: ['Commissioner', 'sans-serif'],
        display: ['Commissioner', 'sans-serif'],
        mono: ['JetBrains Mono', 'SF Mono', 'monospace'],
      },
      fontFeatureSettings: {
        ss01: true,
      },
      lineHeight: {
        'extra-tight': '1.2',
      },
      letterSpacing: {
        'extra-tight': '-0.02em',
        'tight-display': '-0.015em',
        'ultra-tight': '-0.03em',
      },
      borderRadius: {
        DEFAULT: '0.375rem',
        lg: '0.5rem',
        xl: '0.75rem',
        full: '9999px',
      },
      keyframes: {
        reveal: {
          '0%': { transform: 'translateY(0)' },
          '100%': { transform: 'translateY(-100%)' },
        },
        blob: {
          '0%': { transform: 'translate(0px, 0px) scale(1)' },
          '33%': { transform: 'translate(30px, -50px) scale(1.1)' },
          '66%': { transform: 'translate(-20px, 20px) scale(0.9)' },
          '100%': { transform: 'translate(0px, 0px) scale(1)' },
        },
        fadeInUp: {
          from: { opacity: '0', transform: 'translateY(30px)' },
          to: { opacity: '1', transform: 'translateY(0)' },
        },
        scaleIn: {
          from: { opacity: '0', transform: 'scale(0.9) translateY(20px)' },
          to: { opacity: '1', transform: 'scale(1) translateY(0)' },
        },
      },
      animation: {
        reveal: 'reveal .2s ease forwards',
        blob: 'blob 7s infinite',
        'fadeInUp': 'fadeInUp 0.7s cubic-bezier(0.34, 1.56, 0.64, 1) forwards',
        'scaleIn': 'scaleIn 0.8s cubic-bezier(0.34, 1.56, 0.64, 1) forwards',
        'scale-in': 'scaleIn 0.8s cubic-bezier(0.34, 1.56, 0.64, 1) forwards 0.5s',
        ...Object.fromEntries(
          Array.from({ length: 4 }, (_, i) => [
            `stagger-${i + 1}`,
            `fadeInUp 0.7s cubic-bezier(0.34, 1.56, 0.64, 1) forwards ${(i + 1) * 0.1}s`
          ])
        )
      },
      transitionDelay: {
        '100': '100ms',
        '200': '200ms',
        '300': '300ms',
        '400': '400ms',
      },
    },
  },
  plugins: [
    function ({ addComponents }) {
      addComponents({
        '.btn-base': {
          '@apply h-12 px-6 text-base font-medium font-display tracking-tight-display rounded-full transition-colors duration-150 focus:outline-none':
            {},
        },
        '.btn-primary': {
          '@apply btn-base text-white bg-gradient-to-b from-blue-500 to-blue-700 shadow-lg hover:from-blue-600 hover:to-blue-800 dark:from-blue-600 dark:to-blue-800 dark:hover:from-blue-500 dark:hover:to-blue-700 transition-all duration-150 focus:ring-2 focus:ring-blue-400 dark:focus:ring-blue-300':
            {},
        },
        '.btn-secondary': {
          '@apply btn-base border border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-800 focus:ring-1 focus:ring-gray-400/40':
            {},
        },
        '.input': {
          '@apply w-full h-10 px-3 text-sm rounded-full bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 text-gray-900 dark:text-gray-100 placeholder-gray-400 border border-transparent focus:outline-none focus:border-gray-600 focus:ring-1 focus:ring-gray-600 dark:focus:border-gray-500 dark:focus:ring-gray-500':
            {},
        },
        '.textarea': {
          '@apply w-full px-3 py-2 text-sm rounded-md bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 text-gray-900 dark:text-gray-100 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-gray-300/60 transition-all duration-200':
            {},
        },
        '.heading-1': {
           '@apply text-3xl font-semibold leading-extra-tight text-transparent bg-clip-text bg-gradient-to-b from-zinc-900 via-zinc-800 to-zinc-500 tracking-tight-display font-display':
             {},
         },
        '.heading-2': { '@apply text-2xl font-medium font-display tracking-tight-display text-gray-700 dark:text-gray-200': {} },
        '.heading-3': { '@apply text-xl font-medium mb-4 font-display tracking-tight-display text-gray-700 dark:text-gray-200': {} },

        '.text-body': {
          '@apply text-gray-600 dark:text-gray-400 font-sans leading-relaxed':
            {},
        },
        '.text-muted': {
          '@apply text-gray-500 dark:text-gray-400': {},
        },
        '.card': {
          '@apply bg-gray-100 dark:bg-gray-700 rounded-2xl p-6 hover:bg-gray-200 dark:hover:bg-gray-800 transition-colors duration-200':
            {},
        },
        '.badge': {
          '@apply px-2 py-1 text-xs rounded-full': {},
        },
        '.link': {
          '@apply underline decoration-gray-400/60 hover:decoration-gray-700 text-gray-800 dark:text-gray-200 hover:text-gray-900 dark:hover:text-gray-100 transition-colors duration-150':
            {},
        },
      });
    },
  ],
};
