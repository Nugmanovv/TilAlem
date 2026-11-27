// Prevent accidental double submission while preserving normal server forms.
document.querySelectorAll('form[method="post"]').forEach(form => {
  form.addEventListener('submit', () => {
    const button = form.querySelector('button');
    if (button) { button.disabled = true; button.textContent = 'Жіберілуде…'; }
  });
});
