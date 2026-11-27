async function currentApiSession() {
  const response = await fetch('/api/session', {credentials: 'same-origin'});
  if (!response.ok) throw new Error('Тіркелгі тексерілмеді. Бетті жаңартыңыз.');
  const session = await response.json();
  document.querySelector('#api-session').textContent = session.user
    ? `Кірген қолданушы: ${session.user.username} · ${session.user.role === 'admin' ? 'Әкімші' : 'Қолданушы'}`
    : 'Қонақ режимі: GET сұрауларын тексеруге болады. Өзгерту үшін әкімші ретінде кіріңіз.';
  return session;
}

window.ui = SwaggerUIBundle({
  url: '/openapi.json',
  dom_id: '#swagger-ui',
  deepLinking: true,
  defaultModelsExpandDepth: 0,
  displayRequestDuration: true,
  supportedSubmitMethods: ['get', 'post', 'put', 'patch', 'delete'],
  presets: [SwaggerUIBundle.presets.apis],
  requestInterceptor: async request => {
    request.credentials = 'same-origin';
    const target = new URL(request.url, location.origin);
    if (target.origin === location.origin && ['POST', 'PUT', 'PATCH', 'DELETE'].includes((request.method || 'GET').toUpperCase())) {
      const session = await currentApiSession();
      request.headers['X-CSRF-Token'] = session.csrf;
    }
    return request;
  },
  responseInterceptor: response => {
    if (response.url && new URL(response.url, location.origin).pathname.startsWith('/api/auth/')) {
      currentApiSession().catch(() => {});
    }
    return response;
  }
});
currentApiSession().catch(error => { document.querySelector('#api-session').textContent = error.message; });
