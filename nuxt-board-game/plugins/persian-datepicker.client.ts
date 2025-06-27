import { defineNuxtPlugin } from '#app'
import DatePicker from '@alireza-ab/vue3-persian-datepicker'

export default defineNuxtPlugin((nuxtApp) => {
  nuxtApp.vueApp.component('DatePicker', DatePicker);
}); 