// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  runtimeConfig: {
    public: {
      apiBase: ''
    }
  },
  compatibilityDate: "2024-11-01",
  devtools: { enabled: true },
  modules: [
    "@nuxt/icon",
    "@nuxtjs/tailwindcss",
    "@element-plus/nuxt",
    "@nuxt/image",
    "@vueuse/nuxt",
  ],
  css: [
    "~/assets/css/main.css",
    "element-plus/theme-chalk/index.css", // Element Plus default theme
    "element-plus/theme-chalk/dark/css-vars.css", // Element Plus dark theme]
  ],
  postcss: {
    plugins: {
      tailwindcss: {},
      autoprefixer: {},
      "postcss-rtl": {}, // پشتیبانی از راست‌چین
    },
  },
});
