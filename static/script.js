document.addEventListener('DOMContentLoaded', () => {
    const userIdInput = document.getElementById('userId');
    const getRecsBtn = document.getElementById('getRecsBtn');
    const trainBtn = document.getElementById('trainBtn');
    const resultsArea = document.getElementById('resultsArea');
    const resultUserId = document.getElementById('resultUserId');
    const recommendationsList = document.getElementById('recommendationsList');
    const loading = document.getElementById('loading');
    const loadingText = document.getElementById('loadingText');

    getRecsBtn.addEventListener('click', async () => {
        const userId = userIdInput.value;
        if (!userId) {
            alert('Please enter a User ID');
            return;
        }

        showLoading('Fetching recommendations...');
        hideResults();

        try {
            const response = await fetch(`/recommend/${userId}`);
            const data = await response.json();

            if (response.ok) {
                displayRecommendations(userId, data.recommendations);
            } else {
                alert(`Error: ${data.error || 'Unknown error'}`);
            }
        } catch (error) {
            alert(`Network Error: ${error.message}`);
        } finally {
            hideLoading();
        }
    });

    trainBtn.addEventListener('click', async () => {
        if (!confirm('Are you sure you want to retrain the model? This might take a while.')) {
            return;
        }

        showLoading('Training model...');

        try {
            const response = await fetch('/train', { method: 'POST' });
            const data = await response.json();

            if (response.ok) {
                alert(data.message);
            } else {
                alert(`Error: ${data.error || 'Unknown error'}`);
            }
        } catch (error) {
            alert(`Network Error: ${error.message}`);
        } finally {
            hideLoading();
        }
    });

    function displayRecommendations(userId, recommendations) {
        resultUserId.textContent = userId;
        recommendationsList.innerHTML = '';

        if (recommendations.length === 0) {
            recommendationsList.innerHTML = '<p>No recommendations found.</p>';
        } else {
            recommendations.forEach(rec => {
                const div = document.createElement('div');
                div.className = 'rec-item';
                div.innerHTML = `
                    <span class="rec-name">${rec.productName}</span>
                    <span class="rec-rating">Rating: ${rec.rating.toFixed(2)}</span>
                `;
                recommendationsList.appendChild(div);
            });
        }

        resultsArea.classList.remove('hidden');
    }

    function showLoading(text) {
        loadingText.textContent = text;
        loading.classList.remove('hidden');
    }

    function hideLoading() {
        loading.classList.add('hidden');
    }

    function hideResults() {
        resultsArea.classList.add('hidden');
    }
});
