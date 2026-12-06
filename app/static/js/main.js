// Simple demo cart stored in localStorage. Replace with your backend.
const KEY = 'cart', $ = s => document.querySelector(s);
const get = () => {
    try {
        return JSON.parse(localStorage.getItem(KEY)) || []
    } catch (e) {
        return []
    }
};
const save = c => {
    try {
        localStorage.setItem(KEY, JSON.stringify(c))
    } catch (e) {
    }
    count();
};
const money = n => '$' + n.toFixed(2);

function count() {
    const b = $('#cart-count');
    if (b) b.textContent = get().reduce((s, i) => s + i.qty, 0)
}

document.addEventListener('click', e => {
    const b = e.target.closest('.add-cart');
    if (b) {
        const box = b.closest('.product') || document;
        const name = (box.querySelector('h3,h1') || {}).textContent.trim();
        const price = parseFloat((box.querySelector('strong') || document.querySelector('.h3')).textContent.replace(/[^0-9.]/g, '') || 0);
        const img = (box.querySelector('img') || {}).src;
        const qty = parseInt(($('#qty') || {}).value) || 1;
        const c = get(), f = c.find(i => i.name === name);
        f ? f.qty += qty : c.push({name, price, img, qty});
        save(c);
        bootstrap.Toast.getOrCreateInstance($('#toast')).show();
    }
    const t = e.target.closest('.thumb');
    if (t) $('#main-img').src = t.dataset.full;
    const r = e.target.closest('.remove');
    if (r) {
        const c = get();
        c.splice(+r.dataset.i, 1);
        save(c);
        render();
    }
});
document.addEventListener('change', e => {
    if (e.target.matches('.cart-qty')) {
        const c = get();
        c[+e.target.dataset.i].qty = Math.max(1, +e.target.value);
        save(c);
        render();
    }
});

function render() {
    const c = get(), sub = c.reduce((s, i) => s + i.price * i.qty, 0), ship = sub > 75 || !sub ? 0 : 6;
    const body = $('#cart-body');
    if (body) {
        body.innerHTML = c.map((i, n) => `<tr><td><img src="${i.img}" width="56" class="rounded me-2" alt="">${i.name}</td><td>${money(i.price)}</td><td><input type="number" min="1" value="${i.qty}" data-i="${n}" class="form-control cart-qty" style="width:80px" aria-label="Quantity"></td><td>${money(i.price * i.qty)}</td><td><button class="btn btn-sm btn-outline-danger remove" data-i="${n}" aria-label="Remove"><i class="bi bi-trash"></i></button></td></tr>`).join('');
        $('#cart-empty').classList.toggle('d-none', c.length > 0);
    }
    const co = $('#co-items');
    if (co) co.innerHTML = c.map(i => `<li class="d-flex justify-content-between"><span>${i.name} × ${i.qty}</span><span>${money(i.price * i.qty)}</span></li>`).join('');
    if ($('#subtotal')) $('#subtotal').textContent = money(sub);
    if ($('#ship')) $('#ship').textContent = money(ship);
    if ($('#total')) $('#total').textContent = money(sub + ship);
}

document.querySelectorAll('.needs-validation').forEach(f => f.addEventListener('submit', e => {
    if (!f.checkValidity()) {
        e.preventDefault();
        e.stopPropagation()
    }
    f.classList.add('was-validated')
}));
count();
render();


async function toggleWishlist(btn, productId) {
    // 1. Properly query the checked radio button matching the dynamic product ID
    const variant_select = document.querySelector(`input[name="variant_${productId}"]:checked`)
    
    const vari_id = variant_select ? variant_select.value : ''

    const response = await fetch(
        `/wishlist/toggle/${productId}?variant_id=${vari_id}`,
        { method: 'POST' }
    )
    if (response.redirected) return window.location.href = response.url

    const data = await response.json()
    btn.querySelector('i').className = data.added ? 'bi bi-heart-fill text-danger' : 'bi bi-heart';
}
