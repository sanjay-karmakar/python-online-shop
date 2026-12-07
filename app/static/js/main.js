document.addEventListener('click', async e => {
    // e.preventDefault()
    // e.stopPropagation()

    const b = e.target.closest('.add-cart');
    if (!b) return;

    e.preventDefault();

    // Prevent double-clicks while the request is processing
    if (b.disabled) return;

    const prodId = parseInt(b.getAttribute('data-pro-id'))
    const selectedVariant = document.querySelector(`input[name="variant_${prodId}"]:checked`);
    const variId = selectedVariant ? parseInt(selectedVariant.value) : null

    const qtyInput = document.querySelector('#qty');
    const qty = parseInt(qtyInput?.value, 10) || 1;

    // Set loading state
    const originalText = b.innerHTML;
    b.disabled = true;
    b.innerHTML = '<span class="spinner"></span>\n' +
        '  <span>Adding...</span>';

    try {
        const response = await fetch('/add-to-cart', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                product_id: prodId,
                variant_id: variId,
                quantity: qty
            })
        })

        const result = await response.json()
        // console.log(response,result)

        if (response.ok) {
            // 1. Update cart count badge in navbar (if your backend returns the new total)
            const cartBadge = document.querySelector('#cart-count');
            console.log(cartBadge)

            if (cartBadge && result.total_items !== undefined) {
                cartBadge.textContent = result.total_items;
            }

            // 2. Give visual confirmation on the button
            b.innerHTML = 'Added!';

            // 3. Enable Toast message
            showToast(result.message, result.status);
        } else {
            showToast('Something went wrong. Please check your connection and try again.', 'error');
        }

    } catch (e) {
        showToast(`Network error: ${e}`, 'error');
    } finally {
        // Always reset the button after 1.5s, whether it succeeded or failed
        setTimeout(() => {
            b.innerHTML = originalText; // Keep innerHTML here in case originalText has an icon
            b.disabled = false;
        }, 1500);
    }
});


// Toggle wishlist
async function toggleWishlist(btn, productId) {
    const variant_select = document.querySelector(`input[name="variant_${productId}"]:checked`)
    const vari_id = variant_select ? variant_select.value : ''

    const response = await fetch(`/wishlist/toggle/${productId}?variant_id=${vari_id}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
        }
    )
    if (response.redirected) return window.location.href = response.url

    const data = await response.json()
    btn.querySelector('i').className = data.added ? 'bi bi-heart-fill text-danger' : 'bi bi-heart';
}


// Toast Section
function showToast(message, type = 'info', duration = 3000) {
    // 1. Find or create the toast container
    let container = document.getElementById('toast-container');

    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        document.body.appendChild(container);
    } else {
        // Clear any existing toasts first
        container.innerHTML = '';
    }

    // 2. Create the fresh toast element
    const toast = document.createElement('div');
    toast.className = `custom-toast ${type}`;
    toast.innerHTML = `<span>${message}</span><button type="button" class="toast-close" onclick="this.parentElement.remove()">&times;</button>`;

    // 3. Append to container and trigger entry animation
    container.appendChild(toast);
    requestAnimationFrame(() => toast.classList.add('show'));

    // 4. Remove after duration expires
    setTimeout(() => {
        toast.classList.remove('show');
        // Wait for the fade-out transition to finish before removing from DOM
        toast.addEventListener('transitionend', () => toast.remove());
    }, duration);
}




