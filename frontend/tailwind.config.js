/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#8b5cf6',
        secondary: '#6366f1',
        dark: {
          100: '#1f1f1f',
          200: '#171717',
          300: '#0f0f0f',
        }
      }
    },
  },
  plugins: [],
}
