import { useCookie } from '#app'

export default defineNuxtRouteMiddleware((to, from) => {
  // خواندن توکن از کوکی (در کلاینت و سرور در دسترسه)
  const token = useCookie('accessToken').value
  
  const publicRoutes = ['/login']
  
  if (token && to.path === '/login') {
    return navigateTo('/tables')
  }
  
  if (!token && !publicRoutes.includes(to.path)) {
    return navigateTo('/login')
  }
})
