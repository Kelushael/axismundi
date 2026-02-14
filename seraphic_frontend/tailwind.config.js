/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0) rotate(0deg)' },
          '25%': { transform: 'translateY(-20px) rotate(5deg)' },
          '50%': { transform: 'translateY(-10px) rotate(-5deg)' },
          '75%': { transform: 'translateY(-30px) rotate(3deg)' },
        },
        swim: {
          '0%': { left: '-10%', transform: 'scaleX(1)' },
          '45%': { left: '110%', transform: 'scaleX(1)' },
          '50%': { left: '110%', transform: 'scaleX(-1)' },
          '95%': { left: '-10%', transform: 'scaleX(-1)' },
          '100%': { left: '-10%', transform: 'scaleX(1)' },
        },
        aurora: {
          '0%, 100%': { opacity: '0.6', transform: 'translateY(0) scaleY(1)' },
          '50%': { opacity: '0.8', transform: 'translateY(-20px) scaleY(1.1)' },
        },
        wave: {
          '0%, 100%': { transform: 'translateX(-100%) scaleY(1)' },
          '50%': { transform: 'translateX(100%) scaleY(1.2)' },
        }
      },
      animation: {
        float: 'float var(--duration, 8s) ease-in-out infinite',
        swim: 'swim var(--duration, 10s) linear infinite',
        aurora: 'aurora var(--duration, 8s) ease-in-out infinite',
        wave: 'wave var(--duration, 6s) ease-in-out infinite',
      }
    },
  },
  plugins: [],
}