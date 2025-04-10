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
        primary: "rgba(0, 168, 150, 1)", // Or use a CSS variable if you want (see below)
        ghostWhite: "#F8F8FF"
      },
    },
  },
  plugins: [],
};
