/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./pages/**/*.{vue,js,ts}",
    "./components/**/*.{vue,js,ts}",
    "./layouts/**/*.{vue,js,ts}",
    "./app.vue",
  ],
  theme: {
    extend: {
      colors: {
        primary: "rgba(0, 168, 150, 1)",
        "primary-tint-1": "#00E1C9",
        "primary-tint-2": "#87D2CA",
        "primary-tint-3": "#C3FFF9",
        "primary-shade-1": "#006257",
        "primary-shade-2": "#00413A",
        "primary-shade-3": "#002F2A",
        "bg-ghost-white": "#F8F8FF",
        "subtext-3": "#D2D2D2",
        "subtext-2": "#A0A0A0",
        subtext: "#6E6E6E",
        "dark-gray": "#444444",
        "oil-black": "#0C0C0C",
        "warning-green": "#399900",
        "warning-yellow": "#FFCC00",
        "warning-red": "#CC3300",
        "primary-dark": "#006257",
        grayText: "#6E6E6E",
        ghostWhite: "#F8F8FF",
      },
    },
  },
  plugins: [],
};
