// Main JavaScript file for PubMed RAG interface

document.addEventListener('DOMContentLoaded', function() {
    // DOM elements
    const questionInput = document.getElementById('questionInput');
    const askButton = document.getElementById('askButton');
    const loadingState = document.getElementById('loadingState');
    const errorMessage = document.getElementById('errorMessage');
    const errorText = document.getElementById('errorText');
    const answerSection = document.getElementById('answerSection');
    const answerContent = document.getElementById('answerContent');
    const answerModel = document.getElementById('answerModel');
    const sourcesGrid = document.getElementById('sourcesGrid');
    const statsElement = document.getElementById('stats');

    // Load stats on start
    loadStats();

    // Submit button handler
    askButton.addEventListener('click', handleAskQuestion);

    // Submit on Enter (Ctrl+Enter for new line)
    questionInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && !e.ctrlKey && !e.shiftKey) {
            e.preventDefault();
            handleAskQuestion();
        }
    });

    /**
     * Load database statistics
     */
    async function loadStats() {
        try {
            const response = await fetch('/api/stats');
            const stats = await response.json();
            
            if (stats.total_chunks) {
                statsElement.innerHTML = `
                    <div class="stat-item">
                        <span class="stat-value">${formatNumber(stats.total_chunks)}</span>
                        <span class="stat-label">Chunks in DB</span>
                    </div>
                `;
            }
        } catch (error) {
            console.error('Error loading stats:', error);
        }
    }

    /**
     * Main question handling function
     */
    async function handleAskQuestion() {
        const question = questionInput.value.trim();

        if (!question) {
            showError('Please enter a question');
            return;
        }

        // Hide previous results
        hideAllStates();
        showLoading();

        // Disable button
        askButton.disabled = true;

        try {
            const response = await fetch('/api/ask', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    question: question,
                    n_results: 10
                })
            });

            const data = await response.json();

            if (!response.ok || data.error) {
                throw new Error(data.error || 'Server error');
            }

            displayAnswer(data);

        } catch (error) {
            console.error('Error:', error);
            showError(error.message || 'An error occurred while processing your request');
        } finally {
            askButton.disabled = false;
            hideLoading();
        }
    }

    /**
     * Display answer and sources
     */
    function displayAnswer(data) {
        // Display model
        answerModel.textContent = data.model;

        // Process answer and convert [PMID: xxxxx] to clickable links
        const processedAnswer = processAnswerText(data.answer);
        answerContent.innerHTML = processedAnswer;

        // Display sources
        displaySources(data.sources);

        // Show answer section
        answerSection.style.display = 'block';
        
        // Scroll to answer
        setTimeout(() => {
            answerSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);
    }

    /**
     * Process answer text, converting [PMID: xxxxx] to links
     */
    function processAnswerText(text) {
        // Split text into paragraphs
        const paragraphs = text.split('\n\n');
        
        const processedParagraphs = paragraphs.map(para => {
            if (!para.trim()) return '';
            
            // Replace [PMID: xxxxx] with clickable links
            const processed = para.replace(
                /\[PMID:\s*(\d+)\]/gi,
                (match, pmid) => {
                    const url = `https://pubmed.ncbi.nlm.nih.gov/${pmid}/`;
                    return `<a href="${url}" target="_blank" class="pmid-link" title="Open article on PubMed">[PMID: ${pmid}]</a>`;
                }
            );
            
            return `<p>${processed}</p>`;
        });
        
        return processedParagraphs.join('');
    }

    /**
     * Display sources
     */
    function displaySources(sources) {
        if (!sources || sources.length === 0) {
            sourcesGrid.innerHTML = '<p style="color: var(--color-text-dim);">No sources found</p>';
            return;
        }

        sourcesGrid.innerHTML = '';

        sources.forEach((source, index) => {
            const card = createSourceCard(source, index);
            sourcesGrid.appendChild(card);
        });
    }

    /**
     * Create source card
     */
    function createSourceCard(source, index) {
        const card = document.createElement('div');
        card.className = 'source-card';
        
        const pmidUrl = `https://pubmed.ncbi.nlm.nih.gov/${source.pmid}/`;
        
        card.innerHTML = `
            <div class="source-header">
                <a href="${pmidUrl}" target="_blank" class="source-pmid">
                    PMID: ${source.pmid}
                </a>
                <span class="source-similarity">${(source.similarity * 100).toFixed(1)}%</span>
            </div>
            <h4 class="source-title">${escapeHtml(source.title)}</h4>
            <span class="source-category">${escapeHtml(source.category)}</span>
            <p class="source-preview">${escapeHtml(source.text_preview)}</p>
        `;

        return card;
    }

    /**
     * Show loading state
     */
    function showLoading() {
        loadingState.style.display = 'block';
    }

    /**
     * Hide loading state
     */
    function hideLoading() {
        loadingState.style.display = 'none';
    }

    /**
     * Show error
     */
    function showError(message) {
        errorText.textContent = message;
        errorMessage.style.display = 'flex';
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            errorMessage.style.display = 'none';
        }, 5000);
    }

    /**
     * Hide all states
     */
    function hideAllStates() {
        loadingState.style.display = 'none';
        errorMessage.style.display = 'none';
        answerSection.style.display = 'none';
    }

    /**
     * Format number with separators
     */
    function formatNumber(num) {
        return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
    }

    /**
     * Escape HTML
     */
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
});