// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  components: true,
  runtimeConfig: {
    public: {
      apiBase: "",
    },
  },
  compatibilityDate: "2024-11-01",
  devtools: { enabled: true },
  modules: [
    '@pinia/nuxt',
    "@nuxt/icon",
    "@nuxtjs/tailwindcss",
    "@element-plus/nuxt",
    "@nuxt/image",
    "@vueuse/nuxt",
  ],
  css: [
    "~/assets/css/main.css",
    "~/assets/css/notifications.css",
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
  app: {
    head: {
      style: [
        {
          children: `
            html, body, #__nuxt {
              overflow: hidden !important;
              height: 100vh !important;
              width: 100vw !important;
              margin: 0 !important;
              padding: 0 !important;
              position: fixed !important;
            }
          `,
        },
      ],
    },
  },
});
