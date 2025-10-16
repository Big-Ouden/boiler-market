import {heroui} from "@heroui/theme"

/** @type {import('tailwindcss').Config} */
const config = {
  content: [
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
    "./node_modules/@heroui/theme/dist/**/*.{js,ts,jsx,tsx}"
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ["var(--font-sans)"],
        mono: ["var(--font-mono)"],
      },
      colors: {
        'blue-960': '#0f1626', 
        'blue-970': '#0c1220', 
        'blue-980': '#0a0f1a', 
        'blue-990': '#080b14',  
        'blue-999': '#05070d',
        'blue-boiler-light': '#a4aaf7ff',
        'blue-boiler-dark': '#5646e2ff',
      }
    },
  },
  darkMode: "class",
  plugins: [heroui()],
}

module.exports = config;