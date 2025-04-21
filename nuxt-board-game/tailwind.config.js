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
      colors:{
        primary : "rgba(0 ,168 ,150 ,1)",
        "primary-dark": "#006257",
        grayText: "#6E6E6E",
        ghostWhite: "#F8F8FF" 
      }
    },
  },
  plugins: [],
};
