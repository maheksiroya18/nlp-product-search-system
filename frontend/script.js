const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const resultsGrid = document.getElementById('resultsGrid');
const resultCount = document.getElementById('resultCount');
const nlpFeedback = document.getElementById('nlpFeedback');
const filterPills = document.getElementById('filterPills');
const suggestionChips = document.querySelectorAll('.suggestion-chip');

// API endpoint correctly points to /api/search
const API_BASE = '/api/search';

async function performSearch(query) {
    if (!query.trim()) return;

    try {
        const response = await fetch(`${API_BASE}?query=${encodeURIComponent(query)}`);
        const data = await response.json();
        displayResults(data);
    } catch (err) {
        console.error('Search failed:', err);
        resultCount.textContent = 'Error fetching results.';
        resultsGrid.innerHTML = `<div class="empty-state">❌ Search error. Try again.</div>`;
    }
}

function displayResults(data) {
    const { products, extracted_filters, total_results } = data;

    // 1. Update Result Count
    resultCount.innerHTML = `Found <span style="color: var(--primary); font-weight: 700;">${total_results}</span> products`;

    // 2. Clear Results Grid
    resultsGrid.innerHTML = '';

    if (total_results === 0) {
        resultsGrid.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">😢</div>
                <div class="empty-text">No products match your search.</div>
            </div>`;
    } else {
        products.forEach(p => {
            const card = document.createElement('div');
            card.className = 'product-card';
            card.innerHTML = `
                <div class="product-info">
                    <span class="category-tag">${p.category.toUpperCase()}</span>
                    <h3>${p.name}</h3>
                    <div class="price-tag">₹${p.price.toLocaleString()}</div>
                    <p style="color: #64748b; font-size: 0.9rem;">${p.description}</p>
                    <div class="product-footer">
                        <span class="brand-lbl" style="font-weight: 600;">${p.brand.toUpperCase()}</span>
                        <div class="color-lbl" style="font-size: 0.85rem; color: #64748b;">Color: <b>${p.color}</b></div>
                    </div>
                </div>
            `;
            resultsGrid.appendChild(card);
        });
    }

    // 3. Update NLP Feedback
    displayFilters(extracted_filters);
}

function displayFilters(filters) {
    filterPills.innerHTML = '';
    let hasFilters = false;

    Object.entries(filters).forEach(([key, value]) => {
        if (value && key !== 'sort_by') {
            hasFilters = true;
            const pill = document.createElement('div');
            pill.className = 'filter-pill';
            pill.innerHTML = `<span style="font-weight: 600;">${key.replace('_', ' ')}:</span> <span class="val">${value}</span>`;
            filterPills.appendChild(pill);
        }
        if (key === 'sort_by' && value) {
            hasFilters = true;
            const pill = document.createElement('div');
            pill.className = 'filter-pill';
            pill.style.background = '#f43f5e';
            pill.innerHTML = `<span>sort:</span> <span class="val">${value.replace('_', ' ')}</span>`;
            filterPills.appendChild(pill);
        }
    });

    if (hasFilters) {
        nlpFeedback.classList.remove('hidden');
    } else {
        nlpFeedback.classList.add('hidden');
    }
}

searchBtn.addEventListener('click', () => performSearch(searchInput.value));

searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') performSearch(searchInput.value);
});

suggestionChips.forEach(chip => {
    chip.addEventListener('click', () => {
        searchInput.value = chip.textContent;
        performSearch(chip.textContent);
    });
});

// Load default results
performSearch('mobile');
