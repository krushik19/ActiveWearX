// Global ActiveWearX Scripts

document.addEventListener('DOMContentLoaded', () => {
    console.log('ActiveWearX: Innovating Sportswear loaded.');

    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });

    // Search Overlay Toggle
    const searchBtn = document.getElementById('search-btn');
    const searchOverlay = document.getElementById('search-overlay');
    const closeSearch = document.getElementById('close-search');

    if (searchBtn && searchOverlay) {
        searchBtn.addEventListener('click', () => {
            searchOverlay.style.display = 'flex';
            searchOverlay.querySelector('input').focus();
        });

        closeSearch.addEventListener('click', () => {
            searchOverlay.style.display = 'none';
        });

        // Close on escape
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') searchOverlay.style.display = 'none';
        });
    }

    // Use event delegation for Add to Cart to support filtered items
    document.addEventListener('click', async (e) => {
        const btn = e.target.closest('.add-to-cart') || e.target.closest('.btn-primary');
        if (!btn) return;

        const btnText = btn.innerText || '';
        if (btnText.includes('Shop Collection') || btnText.includes('Browse Products') || btnText.includes('Checkout Now') || btnText.includes('Join') || btnText.includes('Sign In') || btnText.includes('Create Account')) return;

        e.preventDefault();

        // Find product ID
        let productId;
        const card = btn.closest('.product-card');
        if (card) {
            const link = card.querySelector('a').getAttribute('href');
            productId = link.split('/').pop();
        } else {
            // Product detail page
            const pathParts = window.location.pathname.split('/');
            productId = pathParts[pathParts.length - 1];
        }

        if (productId && !isNaN(productId)) {
            try {
                const response = await fetch(`/add-to-cart/${productId}`, {
                    method: 'POST',
                    headers: { 'X-Requested-With': 'XMLHttpRequest' }
                });
                const data = await response.json();
                if (data.status === 'success') {
                    showNotification('Item added to cart!');
                    if (typeof updateCartCount === 'function') updateCartCount();
                }
            } catch (err) {
                console.error('Error:', err);
            }
        }
    });
});

function showNotification(message) {
    const notification = document.createElement('div');
    notification.className = 'glass';
    notification.style.cssText = `
        position: fixed;
        bottom: 2rem;
        right: 2rem;
        padding: 1rem 2rem;
        border-radius: 12px;
        border: 1px solid var(--primary-light);
        z-index: 10000;
        animation: slideUp 0.3s ease-out;
        box-shadow: 0 10px 30px rgba(0,0,0,0.5);
    `;
    notification.innerHTML = `<span style="color: var(--accent); margin-right: 0.5rem;">✓</span> ${message}`;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.style.animation = 'slideDown 0.3s ease-in forwards';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Keyframes for notification
const styleSheet = document.createElement('style');
styleSheet.innerHTML = `
    @keyframes slideUp {
        from { transform: translateY(100px); opacity: 0; }
        to { transform: translateY(0); opacity: 1; }
    }
    @keyframes slideDown {
        from { transform: translateY(0); opacity: 1; }
        to { transform: translateY(100px); opacity: 0; }
    }
`;
document.head.appendChild(styleSheet);
