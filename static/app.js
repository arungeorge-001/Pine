// Configuration
const API_BASE_URL = 'http://localhost:8000';

// State
let selectedFile = null;
let documents = [];

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeTabs();
    initializeUpload();
    initializeGenerate();
    initializeSearch();
    initializeDocuments();
    initializeHealth();
    checkApiHealth();
});

// Tab Management
function initializeTabs() {
    const tabButtons = document.querySelectorAll('.tab-button');
    const tabPanes = document.querySelectorAll('.tab-pane');

    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const tabName = button.dataset.tab;

            // Update active states
            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabPanes.forEach(pane => pane.classList.remove('active'));

            button.classList.add('active');
            document.getElementById(tabName).classList.add('active');

            // Load data for specific tabs
            if (tabName === 'documents') {
                loadDocuments();
            } else if (tabName === 'generate' || tabName === 'search') {
                loadDocumentsForDropdown();
            }
        });
    });
}

// Health Check
async function checkApiHealth() {
    const statusIndicator = document.getElementById('status-indicator');
    const statusText = document.getElementById('status-text');

    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();

        if (data.status === 'healthy') {
            statusIndicator.classList.add('online');
            statusText.textContent = 'Online';
        } else {
            statusIndicator.classList.remove('online');
            statusIndicator.classList.add('offline');
            statusText.textContent = 'Degraded';
        }
    } catch (error) {
        statusIndicator.classList.remove('online');
        statusIndicator.classList.add('offline');
        statusText.textContent = 'Offline';
    }
}

// Upload Functionality
function initializeUpload() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const uploadBtn = document.getElementById('uploadBtn');

    console.log('Upload initialized', {uploadArea, fileInput, uploadBtn});

    uploadArea.addEventListener('click', (e) => {
        console.log('Upload area clicked', e.target);
        fileInput.click();
    });

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--primary-color)';
        uploadArea.style.background = '#eef2ff';
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.borderColor = 'var(--border-color)';
        uploadArea.style.background = 'var(--bg-color)';
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--border-color)';
        uploadArea.style.background = 'var(--bg-color)';

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    uploadBtn.addEventListener('click', uploadFile);
}

function handleFileSelect(file) {
    const allowedTypes = ['.pdf', '.docx', '.txt'];
    const fileExtension = '.' + file.name.split('.').pop().toLowerCase();

    if (!allowedTypes.includes(fileExtension)) {
        showToast('Please select a PDF, DOCX, or TXT file', 'error');
        return;
    }

    selectedFile = file;

    document.getElementById('fileName').textContent = file.name;
    document.getElementById('fileSize').textContent = formatFileSize(file.size);
    document.getElementById('fileInfo').style.display = 'flex';
    document.getElementById('uploadResult').style.display = 'none';
}

async function uploadFile() {
    if (!selectedFile) {
        showToast('Please select a file first', 'error');
        return;
    }

    const formData = new FormData();
    formData.append('file', selectedFile);

    const progressContainer = document.getElementById('uploadProgress');
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    const resultBox = document.getElementById('uploadResult');

    progressContainer.style.display = 'block';
    progressFill.style.width = '0%';
    resultBox.style.display = 'none';

    try {
        // Simulate progress
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += 10;
            if (progress <= 90) {
                progressFill.style.width = progress + '%';
            }
        }, 200);

        const response = await fetch(`${API_BASE_URL}/upload`, {
            method: 'POST',
            body: formData
        });

        clearInterval(progressInterval);
        progressFill.style.width = '100%';

        const data = await response.json();

        if (response.ok) {
            progressText.textContent = 'Upload complete!';
            setTimeout(() => {
                progressContainer.style.display = 'none';
                showResult(resultBox, 'success', `
                    <h3><i class="fas fa-check-circle"></i> Upload Successful!</h3>
                    <p><strong>Document ID:</strong> ${data.document_id}</p>
                    <p><strong>Filename:</strong> ${data.filename}</p>
                    <p><strong>Size:</strong> ${formatFileSize(data.file_size)}</p>
                    <p><strong>Pages:</strong> ${data.pages || 'N/A'}</p>
                    <p><strong>Chunks Created:</strong> ${data.chunks_created}</p>
                    <p style="margin-top: 12px;">${data.message}</p>
                `);
                showToast('Document uploaded successfully!', 'success');

                // Reset form
                selectedFile = null;
                document.getElementById('fileInfo').style.display = 'none';
                document.getElementById('fileInput').value = '';
            }, 500);
        } else {
            throw new Error(data.detail || 'Upload failed');
        }
    } catch (error) {
        progressContainer.style.display = 'none';
        showResult(resultBox, 'error', `
            <h3><i class="fas fa-exclamation-circle"></i> Upload Failed</h3>
            <p>${error.message}</p>
        `);
        showToast('Upload failed: ' + error.message, 'error');
    }
}

// Generate Materials
function initializeGenerate() {
    const numItemsSlider = document.getElementById('numItems');
    const numItemsValue = document.getElementById('numItemsValue');
    const refreshBtn = document.getElementById('refreshDocs');
    const generateForm = document.getElementById('generateForm');

    numItemsSlider.addEventListener('input', (e) => {
        numItemsValue.textContent = e.target.value;
    });

    refreshBtn.addEventListener('click', loadDocumentsForDropdown);

    generateForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        await generateContent();
    });

    loadDocumentsForDropdown();
}

async function loadDocumentsForDropdown() {
    try {
        const response = await fetch(`${API_BASE_URL}/documents`);
        const data = await response.json();

        documents = data;

        const selects = [
            document.getElementById('documentSelect'),
            document.getElementById('searchDocumentSelect')
        ];

        selects.forEach(select => {
            if (select.id === 'documentSelect') {
                select.innerHTML = '<option value="">Choose a document...</option>';
            } else {
                select.innerHTML = '<option value="">All Documents</option>';
            }

            data.forEach(doc => {
                const option = document.createElement('option');
                option.value = doc.document_id;
                option.textContent = `${doc.filename} (${formatFileSize(doc.file_size)})`;
                select.appendChild(option);
            });
        });

        if (data.length === 0) {
            showToast('No documents uploaded yet', 'info');
        }
    } catch (error) {
        console.error('Error loading documents:', error);
        showToast('Failed to load documents', 'error');
    }
}

async function generateContent() {
    const documentId = document.getElementById('documentSelect').value;
    const contentType = document.getElementById('contentType').value;
    const learningLevel = document.getElementById('learningLevel').value;
    const numItems = parseInt(document.getElementById('numItems').value);
    const topicFilter = document.getElementById('topicFilter').value.trim();
    const customInstructions = document.getElementById('customInstructions').value.trim();

    if (!documentId) {
        showToast('Please select a document', 'error');
        return;
    }

    const progressDiv = document.getElementById('generateProgress');
    const resultDiv = document.getElementById('generateResult');

    progressDiv.style.display = 'block';
    resultDiv.style.display = 'none';

    const payload = {
        document_id: documentId,
        content_type: contentType,
        learning_level: learningLevel,
        num_items: numItems
    };

    if (topicFilter) payload.topic_filter = topicFilter;
    if (customInstructions) payload.custom_instructions = customInstructions;

    try {
        const response = await fetch(`${API_BASE_URL}/generate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        progressDiv.style.display = 'none';

        if (response.ok) {
            displayGeneratedContent(resultDiv, data);
            showToast(`Generated ${data.total_items} items successfully!`, 'success');
        } else {
            throw new Error(data.detail || 'Generation failed');
        }
    } catch (error) {
        progressDiv.style.display = 'none';
        showResult(resultDiv, 'error', `
            <h3><i class="fas fa-exclamation-circle"></i> Generation Failed</h3>
            <p>${error.message}</p>
        `);
        showToast('Generation failed: ' + error.message, 'error');
    }
}

function displayGeneratedContent(container, data) {
    const contentType = data.content_type;
    let html = `
        <div class="result-box success">
            <h3><i class="fas fa-check-circle"></i> Generated ${data.total_items} Items</h3>
            <p><strong>Content Type:</strong> ${contentType.replace('_', ' ').toUpperCase()}</p>
            <p><strong>Learning Level:</strong> ${data.learning_level}</p>
        </div>
        <div class="generated-content">
    `;

    data.items.forEach((item, index) => {
        html += '<div class="content-item">';

        if (contentType === 'mcq') {
            html += `
                <h4>Question ${index + 1}</h4>
                <p class="question">${item.question}</p>
                <div class="options">
                    ${item.options.map(opt => `
                        <div class="option ${opt.option === item.correct_answer ? 'correct' : ''}">
                            <span class="option-label">${opt.option})</span> ${opt.text}
                        </div>
                    `).join('')}
                </div>
                <div class="explanation">
                    <strong>Explanation:</strong> ${item.explanation}
                </div>
            `;
        } else if (contentType === 'flashcards') {
            html += `
                <h4>Flashcard ${index + 1}</h4>
                <p><strong>Front:</strong> ${item.front}</p>
                <p><strong>Back:</strong> ${item.back}</p>
                ${item.topic ? `<p><em>Topic: ${item.topic}</em></p>` : ''}
            `;
        } else if (contentType === 'short_answer' || contentType === 'exam_questions') {
            html += `
                <h4>Question ${index + 1}</h4>
                <p class="question">${item.question}</p>
                <div class="explanation">
                    <strong>Sample Answer:</strong> ${item.sample_answer}
                </div>
                ${item.key_points ? `
                    <p><strong>Key Points:</strong></p>
                    <ul class="key-points">
                        ${item.key_points.map(point => `<li>${point}</li>`).join('')}
                    </ul>
                ` : ''}
            `;
        } else if (contentType === 'summary' || contentType === 'notes') {
            html += `
                <h4>${item.title || 'Summary'}</h4>
                ${item.main_points ? `
                    <p><strong>Main Points:</strong></p>
                    <ul class="key-points">
                        ${item.main_points.map(point => `<li>${point}</li>`).join('')}
                    </ul>
                ` : ''}
                ${item.detailed_explanation ? `
                    <p><strong>Details:</strong></p>
                    <p>${item.detailed_explanation}</p>
                ` : ''}
                ${item.summary ? `
                    <div class="explanation">
                        <strong>Summary:</strong> ${item.summary}
                    </div>
                ` : ''}
            `;
        } else if (contentType === 'key_concepts') {
            html += `
                <h4>${item.concept}</h4>
                <p><strong>Definition:</strong> ${item.definition}</p>
                <p><strong>Importance:</strong> ${item.importance}</p>
                ${item.examples ? `
                    <p><strong>Examples:</strong></p>
                    <ul class="key-points">
                        ${item.examples.map(ex => `<li>${ex}</li>`).join('')}
                    </ul>
                ` : ''}
            `;
        }

        html += '</div>';
    });

    html += '</div>';
    container.innerHTML = html;
    container.style.display = 'block';
}

// Search
function initializeSearch() {
    const topKSlider = document.getElementById('topK');
    const topKValue = document.getElementById('topKValue');
    const searchForm = document.getElementById('searchForm');

    topKSlider.addEventListener('input', (e) => {
        topKValue.textContent = e.target.value;
    });

    searchForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        await performSearch();
    });
}

async function performSearch() {
    const query = document.getElementById('searchQuery').value.trim();
    const documentId = document.getElementById('searchDocumentSelect').value;
    const topK = parseInt(document.getElementById('topK').value);

    if (!query) {
        showToast('Please enter a search query', 'error');
        return;
    }

    const progressDiv = document.getElementById('searchProgress');
    const resultsDiv = document.getElementById('searchResults');

    progressDiv.style.display = 'block';
    resultsDiv.innerHTML = '';

    const payload = { query, top_k: topK };
    if (documentId) payload.document_id = documentId;

    try {
        const response = await fetch(`${API_BASE_URL}/search`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        progressDiv.style.display = 'none';

        if (response.ok) {
            displaySearchResults(resultsDiv, data);
            showToast(`Found ${data.total_results} results`, 'success');
        } else {
            throw new Error(data.detail || 'Search failed');
        }
    } catch (error) {
        progressDiv.style.display = 'none';
        resultsDiv.innerHTML = `
            <div class="result-box error">
                <h3><i class="fas fa-exclamation-circle"></i> Search Failed</h3>
                <p>${error.message}</p>
            </div>
        `;
        showToast('Search failed: ' + error.message, 'error');
    }
}

function displaySearchResults(container, data) {
    if (data.total_results === 0) {
        container.innerHTML = `
            <div class="result-box info">
                <h3><i class="fas fa-info-circle"></i> No Results</h3>
                <p>No matching content found for your query.</p>
            </div>
        `;
        return;
    }

    let html = `
        <div class="result-box success">
            <h3><i class="fas fa-check-circle"></i> Found ${data.total_results} Results</h3>
            <p>Query: "${data.query}"</p>
        </div>
    `;

    data.results.forEach((result, index) => {
        html += `
            <div class="search-result-item">
                <span class="score">Score: ${(result.score * 100).toFixed(1)}%</span>
                <div class="content">${result.content}</div>
                <div class="metadata">
                    <strong>Source:</strong> ${result.metadata.filename || 'Unknown'}
                    | <strong>Chunk:</strong> ${result.metadata.chunk_index || 'N/A'}
                </div>
            </div>
        `;
    });

    container.innerHTML = html;
}

// Documents
function initializeDocuments() {
    const refreshBtn = document.getElementById('refreshDocsList');
    refreshBtn.addEventListener('click', loadDocuments);
}

async function loadDocuments() {
    const loadingDiv = document.getElementById('documentsLoading');
    const listDiv = document.getElementById('documentsList');

    loadingDiv.style.display = 'block';
    listDiv.innerHTML = '';

    try {
        const response = await fetch(`${API_BASE_URL}/documents`);
        const data = await response.json();

        loadingDiv.style.display = 'none';

        if (data.length === 0) {
            listDiv.innerHTML = `
                <div class="result-box info">
                    <h3><i class="fas fa-info-circle"></i> No Documents</h3>
                    <p>You haven't uploaded any documents yet. Go to the Upload tab to get started!</p>
                </div>
            `;
            return;
        }

        displayDocuments(listDiv, data);
    } catch (error) {
        loadingDiv.style.display = 'none';
        listDiv.innerHTML = `
            <div class="result-box error">
                <h3><i class="fas fa-exclamation-circle"></i> Error Loading Documents</h3>
                <p>${error.message}</p>
            </div>
        `;
    }
}

function displayDocuments(container, docs) {
    let html = '';

    docs.forEach(doc => {
        const icon = getFileIcon(doc.filename);
        const uploadDate = new Date(doc.upload_date).toLocaleDateString();

        html += `
            <div class="document-card">
                <div class="document-info">
                    <div class="document-icon">
                        <i class="${icon}"></i>
                    </div>
                    <div class="document-details">
                        <h3>${doc.filename}</h3>
                        <div class="document-meta">
                            <span><i class="fas fa-calendar"></i> ${uploadDate}</span>
                            <span><i class="fas fa-hdd"></i> ${formatFileSize(doc.file_size)}</span>
                            ${doc.pages ? `<span><i class="fas fa-file-alt"></i> ${doc.pages} pages</span>` : ''}
                            <span><i class="fas fa-cube"></i> ${doc.chunks_count} chunks</span>
                        </div>
                    </div>
                </div>
                <div class="document-actions">
                    <button class="btn-icon" onclick="viewDocument('${doc.document_id}')" title="View Details">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="btn-icon danger" onclick="deleteDocument('${doc.document_id}', '${doc.filename}')" title="Delete">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `;
    });

    container.innerHTML = html;
}

function getFileIcon(filename) {
    const ext = filename.split('.').pop().toLowerCase();
    const icons = {
        'pdf': 'fas fa-file-pdf',
        'docx': 'fas fa-file-word',
        'doc': 'fas fa-file-word',
        'txt': 'fas fa-file-alt'
    };
    return icons[ext] || 'fas fa-file';
}

async function viewDocument(documentId) {
    try {
        const response = await fetch(`${API_BASE_URL}/documents/${documentId}`);
        const doc = await response.json();

        if (response.ok) {
            const uploadDate = new Date(doc.upload_date).toLocaleString();
            showToast(`
                Document: ${doc.filename}<br>
                Size: ${formatFileSize(doc.file_size)}<br>
                Uploaded: ${uploadDate}<br>
                Chunks: ${doc.chunks_count}
            `, 'info');
        }
    } catch (error) {
        showToast('Failed to load document details', 'error');
    }
}

async function deleteDocument(documentId, filename) {
    if (!confirm(`Are you sure you want to delete "${filename}"?`)) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/documents/${documentId}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            showToast('Document deleted successfully', 'success');
            loadDocuments();
            loadDocumentsForDropdown();
        } else {
            throw new Error('Delete failed');
        }
    } catch (error) {
        showToast('Failed to delete document', 'error');
    }
}

// Health Check
function initializeHealth() {
    const runHealthBtn = document.getElementById('runHealthCheck');
    runHealthBtn.addEventListener('click', performHealthCheck);
}

async function performHealthCheck() {
    const loadingDiv = document.getElementById('healthLoading');
    const resultsDiv = document.getElementById('healthResults');
    const statsSection = document.getElementById('statsSection');

    loadingDiv.style.display = 'block';
    resultsDiv.innerHTML = '';
    statsSection.style.display = 'none';

    try {
        // Health Check
        const healthResponse = await fetch(`${API_BASE_URL}/health`);
        const healthData = await healthResponse.json();

        // Stats
        const statsResponse = await fetch(`${API_BASE_URL}/stats`);
        const statsData = await statsResponse.json();

        loadingDiv.style.display = 'none';

        displayHealthResults(resultsDiv, healthData);
        displayStats(statsSection, statsData);

        showToast('Health check completed', 'success');
    } catch (error) {
        loadingDiv.style.display = 'none';
        resultsDiv.innerHTML = `
            <div class="result-box error">
                <h3><i class="fas fa-exclamation-circle"></i> Health Check Failed</h3>
                <p>${error.message}</p>
            </div>
        `;
        showToast('Health check failed', 'error');
    }
}

function displayHealthResults(container, data) {
    const timestamp = new Date(data.timestamp).toLocaleString();

    let html = `
        <div class="health-item">
            <div class="label">
                <i class="fas fa-server"></i>
                API Server
            </div>
            <span class="status ${data.status === 'healthy' ? 'healthy' : 'unhealthy'}">
                ${data.status === 'healthy' ? 'Healthy' : 'Degraded'}
            </span>
        </div>
        <div class="health-item">
            <div class="label">
                <i class="fas fa-database"></i>
                Pinecone Vector Store
            </div>
            <span class="status ${data.pinecone_connected ? 'healthy' : 'unhealthy'}">
                ${data.pinecone_connected ? 'Connected' : 'Disconnected'}
            </span>
        </div>
        <div class="health-item">
            <div class="label">
                <i class="fas fa-brain"></i>
                AI Provider
            </div>
            <span class="status healthy">
                ${data.ai_provider.charAt(0).toUpperCase() + data.ai_provider.slice(1)}
            </span>
        </div>
        <p style="text-align: center; color: var(--text-secondary); margin-top: 16px; font-size: 14px;">
            Last checked: ${timestamp}
        </p>
    `;

    container.innerHTML = html;
}

function displayStats(container, data) {
    let html = `
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">${data.documents_count}</div>
                <div class="stat-label">Documents</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">${data.vector_store.total_vectors || 0}</div>
                <div class="stat-label">Total Vectors</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">${data.vector_store.dimension || 384}</div>
                <div class="stat-label">Vector Dimension</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">${data.ai_provider.toUpperCase()}</div>
                <div class="stat-label">AI Provider</div>
            </div>
        </div>
    `;

    document.getElementById('statsContent').innerHTML = html;
    container.style.display = 'block';
}

// Utility Functions
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function showResult(container, type, content) {
    container.className = `result-box ${type}`;
    container.innerHTML = content;
    container.style.display = 'block';
}

function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.innerHTML = message;
    toast.className = `toast ${type} show`;

    setTimeout(() => {
        toast.classList.remove('show');
    }, 4000);
}

// Auto-refresh health status every 30 seconds
setInterval(checkApiHealth, 30000);
