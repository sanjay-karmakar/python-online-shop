function updateTrackVisual(minVal, maxVal) {
    const minInput = document.getElementById('min_price');
    const track = document.getElementById('sliderTrack');
    const rangeMin = parseInt(minInput.min);
    const rangeMax = parseInt(minInput.max);

    const percent1 = ((minVal - rangeMin) / (rangeMax - rangeMin)) * 100;
    const percent2 = ((maxVal - rangeMin) / (rangeMax - rangeMin)) * 100;
    track.style.background = `linear-gradient(to right, #c2c2c2 ${percent1}%, #2874f0 ${percent1}%, #2874f0 ${percent2}%, #c2c2c2 ${percent2}%)`;
}


function updateTrackVisual(minVal, maxVal) {
    const minInput = document.getElementById('min_price');
    const track = document.getElementById('sliderTrack');
    const minTooltip = document.getElementById('minTooltip');
    const maxTooltip = document.getElementById('maxTooltip');

    const rangeMin = parseInt(minInput.min);
    const rangeMax = parseInt(minInput.max);

    const percent1 = ((minVal - rangeMin) / (rangeMax - rangeMin)) * 100;
    const percent2 = ((maxVal - rangeMin) / (rangeMax - rangeMin)) * 100;

    // Update blue active track
    track.style.background = `linear-gradient(to right, #c2c2c2 ${percent1}%, #2874f0 ${percent1}%, #2874f0 ${percent2}%, #c2c2c2 ${percent2}%)`;

    // Position floating tooltips (accounting for the 8px thumb radius offset)
    if (minTooltip && maxTooltip) {
        minTooltip.style.left = `calc(${percent1}% + (${8 - percent1 * 0.16}px))`;
        maxTooltip.style.left = `calc(${percent2}% + (${8 - percent2 * 0.16}px))`;

        // Merge into one bubble if handles are close (< 18% apart) so numbers don't overlap
        if (percent2 - percent1 < 18) {
            minTooltip.textContent = `$${minVal} - $${maxVal}`;
            minTooltip.style.left = `calc(${(percent1 + percent2) / 2}% + (${8 - ((percent1 + percent2) / 2) * 0.16}px))`;
            maxTooltip.style.display = 'none';
        } else {
            minTooltip.textContent = `$${minVal}`;
            maxTooltip.textContent = `$${maxVal}`;
            maxTooltip.style.display = 'block';
        }
    }
}

function syncFromSlider() {
    const minInput = document.getElementById('min_price');
    const maxInput = document.getElementById('max_price');

    let minVal = parseInt(minInput.value);
    let maxVal = parseInt(maxInput.value);

    if (minVal > maxVal) {
        [minVal, maxVal] = [maxVal, minVal];
    }

    updateTrackVisual(minVal, maxVal);
}

// Calling all filters
function applyFilters() {
    const url = new URL(window.location.href);

    url.searchParams.delete('category');
    document.querySelectorAll('.category-checkbox:checked').forEach(cb => {
        url.searchParams.append('category', cb.value);
    });

    const sortSelect = document.getElementById('sort_by');
    if (sortSelect) {
        url.searchParams.set('sort_by', sortSelect.value);
    }

    const minInput = document.getElementById('min_price');
    const maxInput = document.getElementById('max_price');
    if (minInput && maxInput) {
        const minVal = Math.min(parseInt(minInput.value), parseInt(maxInput.value));
        const maxVal = Math.max(parseInt(minInput.value), parseInt(maxInput.value));
        url.searchParams.set('min_price', minVal);
        url.searchParams.set('max_price', maxVal);
    }

    url.searchParams.set('page', 1);
    window.location.href = url.toString();
}

document.addEventListener('DOMContentLoaded', () => {
    const minInput = document.getElementById('min_price');
    const maxInput = document.getElementById('max_price');
    if (minInput && maxInput) {
        updateTrackVisual(parseInt(minInput.value), parseInt(maxInput.value));
    }
});