// Add to cart
document.addEventListener('click', async e => {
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
            // console.log(cartBadge)

            if (cartBadge && result.total_items !== undefined) {
                cartBadge.textContent = result.total_items;
            }

            // 2. Give visual confirmation on the button
            b.innerHTML = 'Added!';

            // 3. Enable Toast message
            showToast(result.message, result.status || 'success');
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


// updateCart
async function updateCart(event, cartItemId, action = 'default') {
    if (event) event.preventDefault();
    // Your existing async cart logic goes here...
    // console.log(`Updating item ${cartItemId} with action: ${action}`);

    const loader = document.querySelector('#loader-overlay')

    try {
        // Quantity increase/decrease section
        const quantityInput = document.querySelector(`#quantity-${cartItemId}`);
        let newQty = null;

        if (quantityInput) {
            const prevQty = parseInt(quantityInput.dataset.prev || quantityInput.defaultValue, 10);
            newQty = parseInt(quantityInput.value, 10) || 0;

            // Detect increase vs decrease directly when action isn't 'remove'
            if (action === 'default') {
                if (newQty > prevQty) {
                    action = 'increase';
                } else if (newQty < prevQty) {
                    action = 'decrease';
                } else {
                    return; // Value didn't actually change
                }
                // Save the new value so the next change compares against it
                quantityInput.dataset.prev = newQty;
            }
        }

        // SweetAlert confirmation before deleting an item
        const willDelete = action === 'remove' || (quantityInput && newQty < 1);
        if (willDelete) {
            const confirmResult = await Swal.fire({
                title: 'Remove item?',
                text: 'Are you sure, you want to remove this item from your cart?',
                icon: 'warning',
                showCancelButton: true,
                confirmButtonColor: '#dc3545',
                cancelButtonColor: '#6c757d',
                confirmButtonText: 'Yes, remove it'
            });

            // If user cancels, restore the previous input value (if changed via input) and stop
            if (!confirmResult.isConfirmed) {
                if (quantityInput && action !== 'remove') {
                    const prevQty = parseInt(quantityInput.dataset.prev || quantityInput.defaultValue, 10);
                    quantityInput.value = prevQty;
                }
                return;
            }
        }

        const loaderText = document.querySelector('#loader-text');
        if (loaderText) {
            if (action === 'increase' || action === 'decrease') {
                loaderText.textContent = 'Updating...';
            } else {
                loaderText.textContent = 'Removing...';
            }
        }
        if (loader) loader.style.display = 'flex';


        const response = await fetch(`/cart`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                cart_item_id: cartItemId,
                action: action,
                quantity: newQty
            })
        })

        const result = await response.json()

        if (!response.ok) {
            showToast(result.message || 'Failed to update cart.', 'error');
            return;
        }

        // Update header cart badge
        const cartBadge = document.querySelector('#cart-count');
        if (cartBadge && result.total_items !== undefined) {
            cartBadge.textContent = result.total_items;
        }

        // Remove the deleted table row
        if (result.removed) {
            const row = document.querySelector(`#row-${cartItemId}`);
            row?.remove();
        } else {
            const itemTotalElement = document.querySelector(`#item-total-${cartItemId}`);
            if (itemTotalElement) {
                itemTotalElement.textContent = `$${result.item_total}`;
            }
        }

        // If the entire cart was deleted, swap the container with the empty message
        if (result.cart_deleted) {
            document.querySelector('#cart-wrapper').innerHTML = `
                    <p id="cart-empty" class="text-center py-5">
                        Your cart is empty.
                        <a href="/shop">Continue shopping</a>
                    </p>`
            showToast(result.message || 'Cart is now empty', result.status || 'success');
        } else {
            // Update Order Summary & Header Badge
            document.querySelector('#subtotal-item').textContent = `Subtotal (${result.total_items} items)`
            document.querySelector('#subtotal').innerHTML = `$${result.cart_subtotal}`
            document.querySelector('#ship').innerHTML = `$${result.shipping}`
            document.querySelector('#total').innerHTML = `$${result.grand_total}`
            document.querySelector('#cart-count').textContent = result.total_items
        }

        // Show success toast
        showToast(result.message || 'Cart updated', result.status || 'success');

    } catch (e) {
        showToast(`Network error: ${e}`, 'error');
    } finally {
        if (loader) loader.style.display = 'none';  // Disable loader when done
    }
}


// Toggle wishlist
async function toggleWishlist(btn, productId) {
    const variant_select = document.querySelector(`input[name="variant_${productId}"]:checked`);
    const raw_vari_id = variant_select ? variant_select.value : btn.dataset.variantId;
    const vari_id = (raw_vari_id && raw_vari_id !== 'None' && raw_vari_id !== 'null') ? raw_vari_id : '';

    const response = await fetch(`/wishlist/toggle/${productId}?variant_id=${vari_id}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
        }
    )
    if (response.redirected) return window.location.href = response.url

    const data = await response.json()

    if (!response.ok || data.status === 'error') {
        showToast(data.message || 'Failed to update wishlist.', 'error');
        return;
    }

    btn.querySelector('i').className = data.added ? 'bi bi-heart-fill text-danger' : 'bi bi-heart';

    // If removed while on the /wishlist page, remove the product card from the grid
    if (!data.added && window.location.pathname === '/wishlist') {
        const cardCol = btn.closest('.col-6, .col-md-4, .col-lg-3');
        const gridRow = cardCol?.parentElement;
        cardCol?.remove();

        // If that was the last item, replace the empty grid with the empty state message
        if (gridRow && gridRow.children.length === 0) {
            gridRow.outerHTML = `
                <div class="card border-0 bg-light text-center py-5">
                    <div class="card-body">
                        <i class="bi bi-heart display-5 text-muted"></i>
                        <p class="text-muted mt-3 mb-3">Your wishlist is currently empty.</p>
                        <a href="/shop" class="btn btn-brand btn-sm">Explore Products</a>
                    </div>
                </div>`;
        }
        showToast(data.added ? 'Added to wishlist!' : 'Removed from wishlist.', data.added ? 'success' : 'info');
    }
}


// Default address
document.querySelectorAll('input[name="default_address"]').forEach(radio => {
    radio.addEventListener('change', async (e) => {
        const selectedAddressId = radio.value; // or e.target.value
        // console.log('Selected Address ID:', selectedAddressId);

        const loader = document.querySelector('#loader-overlay')

        try {
            const loaderText = document.querySelector('#loader-text');
            loaderText.textContent = 'Updating...';
            if (loader) loader.style.display = 'flex';

            const response = await fetch(`/set-default-address`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    selectedAddressId: selectedAddressId
                })
            })

            const result = await response.json()

            if (!response.ok) {
                showToast(result.message || 'Failed to update default address.', 'error');
                return;
            }

            // Reset all address cards to bg-white and remove any existing "Default" badges
            document.querySelectorAll('input[name="default_address"]').forEach(r => {
                const card = r.closest('.border.rounded');
                if (card) {
                    card.classList.remove('bg-light');
                    card.classList.add('bg-white');
                }
                const existingBadge = card?.querySelector('.badge.bg-secondary');
                existingBadge?.remove();
            });

            document.querySelectorAll('.address-card').forEach(card => {
                const isDefault = card.dataset.id === selectedAddressId;

                card.classList.toggle('bg-light', isDefault);
                card.classList.toggle('bg-white', !isDefault);
                card.querySelector('.default-badge')?.classList.toggle('d-none', !isDefault);
                card.querySelector('.delete-address-btn')?.classList.toggle('d-none', isDefault);
            });

            // Show success toast
            showToast(result.message || 'Default address updated.', result.status || 'success');
        } catch (e) {
            showToast(`Network error: ${e}`, 'error');
        } finally {
            if (loader) loader.style.display = 'none';  // Disable loader when done
        }
    });
});


// Address section in checkout
document.querySelectorAll('input[name="address_id"]').forEach(radio => {
    radio.addEventListener('change', () => {
        const newAddrBox = document.getElementById('new-address');
        newAddrBox.classList.toggle('d-none', radio.value !== 'new');
    });
});


// Toast message
function showToast(message, type = 'info', duration = 2000) {
    let container = document.getElementById('toast-container');

    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        document.body.appendChild(container);
    } else {
        container.innerHTML = '';
    }

    const toast = document.createElement('div');
    toast.className = `custom-toast ${type}`;
    toast.innerHTML = `<span>${message}</span><button type="button" class="toast-close" onclick="this.parentElement.remove()">&times;</button>`;

    container.appendChild(toast);
    requestAnimationFrame(() => toast.classList.add('show'));

    // Auto-dismiss after duration
    setTimeout(() => {
        toast.classList.remove('show');
        // Guaranteed removal after 500ms fade-out (even if CSS transition isn't defined)
        setTimeout(() => toast.remove(), 500);
    }, duration);
}
