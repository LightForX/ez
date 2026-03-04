// Shared lead form handler used across pages.
// Attach by adding: data-lead-form="1" and optionally data-lead-source="..."

function _showLeadSuccess(formEl) {
  const msg = formEl.querySelector('[data-success-message]');
  if (!msg) return;
  msg.style.display = 'flex';

  // Confetti
  if (typeof confetti === 'function') {
    confetti({ particleCount: 120, spread: 80, origin: { y: 0.6 } });
    setTimeout(() => {
      confetti({ particleCount: 60, angle: 60, spread: 55, origin: { x: 0 } });
      confetti({ particleCount: 60, angle: 120, spread: 55, origin: { x: 1 } });
    }, 200);
  }

  window.setTimeout(() => {
    msg.style.display = 'none';
  }, 5000);
}

async function _submitLeadForm(formEl) {
  const fd = new FormData(formEl);
  const payload = {
    name: (fd.get('name') || '').toString(),
    email: (fd.get('email') || '').toString(),
    phone: (fd.get('phone') || '').toString(),
    business: (fd.get('business') || '').toString(),
    message: (fd.get('message') || '').toString(),
    preferred_time: (fd.get('preferred_time') || '').toString(),
    source: formEl.getAttribute('data-lead-source') || 'lead-form',
    page_url: window.location.href
  };

  const res = await fetch('/api/contact', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.message || 'Submission failed');
  }
  return data;
}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('form[data-lead-form="1"]').forEach((formEl) => {
    formEl.addEventListener('submit', async (evt) => {
      evt.preventDefault();
      const btn = formEl.querySelector('button[type="submit"]');
      const originalText = btn ? btn.innerHTML : '';
      if (btn) {
        btn.disabled = true;
        btn.innerHTML = 'Sending...';
      }
      try {
        await _submitLeadForm(formEl);
        formEl.reset();
        _showLeadSuccess(formEl);
      } catch (e) {
        const msg = formEl.querySelector('[data-success-message]');
        if (msg) {
          if (!msg.dataset.originalHtml) msg.dataset.originalHtml = msg.innerHTML;
          msg.innerHTML = '<i class="fas fa-exclamation-circle"></i> Something went wrong. Please try again or call us.';
          msg.style.display = 'flex';
          msg.style.color = '#dc2626';
          setTimeout(() => {
            msg.style.display = 'none';
            msg.style.color = '';
            msg.innerHTML = msg.dataset.originalHtml || '';
          }, 5000);
        }
        console.error('Lead form submit failed:', e);
      } finally {
        if (btn) {
          btn.disabled = false;
          btn.innerHTML = originalText;
        }
      }
    });
  });
});

