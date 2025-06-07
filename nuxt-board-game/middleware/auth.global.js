export default defineNuxtRouteMiddleware((to, from) => {
  // چک کردن وجود توکن در localStorage
  const token = process.client ? localStorage.getItem('accessToken') : null
  
  // صفحات عمومی که نیاز به لاگین ندارن
  const publicRoutes = ['/login']
  
  // اگر در صفحه لاگین هستیم و توکن داریم، به داشبورد بریم
  if (token && to.path === '/login') {
    return navigateTo('/tables')
  }
  
  // اگر توکن نداریم و در صفحه عمومی نیستیم، به لاگین بریم
  if (!token && !publicRoutes.includes(to.path)) {
    return navigateTo('/login')
  }
})