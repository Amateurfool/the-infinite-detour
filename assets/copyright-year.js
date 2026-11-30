document.querySelectorAll('[data-tid-year]').forEach(node => { const year = new Date().getFullYear(); node.textContent = year > 2026 ? '2026–' + year : '2026'; });
