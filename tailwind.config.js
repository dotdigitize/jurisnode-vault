/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#18212f',
        field: '#eef3f7',
        steel: '#486174',
        signal: '#0f766e',
        amberline: '#b45309'
      }
    }
  },
  plugins: []
};
