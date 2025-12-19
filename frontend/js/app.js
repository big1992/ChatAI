// Main Application Logic

class ChatApp {
    constructor() {
        this.currentConversationId = null;
        this.apiBase = import.meta.env.VITE_API_BASE_URL || '/api';
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadConversations();
        this.loadVectorStats();
        this.setupKnowledgeBase();
    }

    setupEventListeners() {
        // Send message
        document.getElementById('sendBtn').addEventListener('click', () => this.sendMessage());
        document.getElementById('chatInput').addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // Auto-resize textarea
        document.getElementById('chatInput').addEventListener('input', (e) => {
            autoResizeTextarea(e.target);
        });

        // New chat
        document.getElementById('newChatBtn').addEventListener('click', () => this.newChat());

        // File upload
        document.getElementById('uploadBtn').addEventListener('click', () => {
            document.getElementById('fileInput').click();
        });

        document.getElementById('fileInput').addEventListener('change', (e) => {
            this.handleFileUpload(e.target.files[0]);
        });

        // Sidebar toggle
        const sidebarToggle = document.getElementById('sidebarToggle');
        if (sidebarToggle) {
            sidebarToggle.addEventListener('click', () => {
                const sidebar = document.getElementById('sidebar');
                const backdrop = document.getElementById('sidebarBackdrop');
                const isOpen = sidebar.classList.contains('open');

                sidebar.classList.toggle('open');
                if (backdrop) {
                    backdrop.classList.toggle('active', !isOpen);
                }
            });
        }

        // Sidebar backdrop click
        const backdrop = document.getElementById('sidebarBackdrop');
        if (backdrop) {
            backdrop.addEventListener('click', () => {
                document.getElementById('sidebar').classList.remove('open');
                backdrop.classList.remove('active');
            });
        }

        // Knowledge Base toggle
        const kbToggleBtn = document.getElementById('kbToggleBtn');
        if (kbToggleBtn) {
            kbToggleBtn.addEventListener('click', () => {
                const kbPanel = document.getElementById('knowledgeBasePanel');
                kbPanel.classList.toggle('open');
            });
        }
    }

    async sendMessage() {
        const input = document.getElementById('chatInput');
        const message = input.value.trim();

        if (!message) return;

        const sendBtn = document.getElementById('sendBtn');
        const chatMessages = document.getElementById('chatMessages');

        // Disable input during processing
        sendBtn.disabled = true;
        input.disabled = true;
        input.style.opacity = '0.5';

        // Clear input
        input.value = '';
        autoResizeTextarea(input);

        // Hide welcome screen
        const welcomeScreen = document.querySelector('.welcome-screen');
        if (welcomeScreen) {
            welcomeScreen.remove();
        }

        // Add user message to UI
        chatMessages.appendChild(createMessageBubble('user', message, new Date()));
        chatMessages.scrollTop = chatMessages.scrollHeight;

        // Show RAG progress indicator
        const ragProgress = document.createElement('div');
        ragProgress.className = 'rag-progress';
        ragProgress.innerHTML = `
            <div class="rag-progress-content">
                <div class="rag-progress-icon">🔍</div>
                <div class="rag-progress-text">กำลังค้นหาเอกสารที่เกี่ยวข้อง...</div>
            </div>
        `;
        chatMessages.appendChild(ragProgress);
        chatMessages.scrollTop = chatMessages.scrollHeight;

        try {
            const response = await fetch(`${this.apiBase}/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message,
                    conversationId: this.currentConversationId
                })
            });

            const data = await response.json();

            if (!data.success) {
                throw new Error(data.message);
            }

            // Update progress to show RAG completion
            if (data.data.ragEnabled && data.data.context) {
                ragProgress.querySelector('.rag-progress-text').textContent =
                    `✅ พบเอกสารที่เกี่ยวข้อง ${data.data.context.length} ชิ้น - กำลังสร้างคำตอบ...`;
                ragProgress.querySelector('.rag-progress-icon').textContent = '🤖';
            } else {
                ragProgress.querySelector('.rag-progress-text').textContent = '🤖 กำลังสร้างคำตอบ...';
                ragProgress.querySelector('.rag-progress-icon').textContent = '🤖';
            }

            // Small delay to show the message
            await new Promise(resolve => setTimeout(resolve, 500));

            // Remove progress indicator
            ragProgress.remove();

            // Update conversation ID
            if (!this.currentConversationId) {
                this.currentConversationId = data.data.conversationId;
                this.loadConversations();
            }

            // Add assistant message
            const assistantMessage = createMessageBubble('assistant', data.data.message, new Date());

            // Add RAG indicator if context was used
            if (data.data.ragEnabled && data.data.context) {
                const messageContent = assistantMessage.querySelector('.message-content');
                const ragIndicator = document.createElement('div');
                ragIndicator.className = 'rag-indicator';
                ragIndicator.innerHTML = `
                    <div style="margin-top: 8px; padding: 8px; background: rgba(99, 102, 241, 0.1); border-left: 3px solid #6366f1; border-radius: 4px; font-size: 0.85rem;">
                        📚 <strong>RAG Active:</strong> ใช้ข้อมูลจาก ${data.data.context.length} เอกสาร
                    </div>
                `;
                messageContent.appendChild(ragIndicator);
            }

            // Add function calls if any
            if (data.data.functionCalls && data.data.functionCalls.length > 0) {
                const messageContent = assistantMessage.querySelector('.message-content');
                data.data.functionCalls.forEach(fc => {
                    messageContent.appendChild(createFunctionCallDisplay(fc));
                });
            }

            chatMessages.appendChild(assistantMessage);
            chatMessages.scrollTop = chatMessages.scrollHeight;

        } catch (error) {
            console.error('Error sending message:', error);
            // Remove progress indicator on error
            const progressEl = document.querySelector('.rag-progress');
            if (progressEl) progressEl.remove();
            showToast(`❌ เกิดข้อผิดพลาด: ${error.message}`, 'error');
        } finally {
            // Re-enable input
            sendBtn.disabled = false;
            input.disabled = false;
            input.style.opacity = '1';
            input.focus();
        }
    }

    async loadConversations() {
        try {
            const response = await fetch(`${this.apiBase}/conversations`);
            const data = await response.json();

            if (!data.success) return;

            const list = document.getElementById('conversationsList');
            list.innerHTML = '';

            data.data.forEach(conv => {
                const item = createConversationItem(conv);

                if (conv.id === this.currentConversationId) {
                    item.classList.add('active');
                }

                // Main item click loads conversation
                item.addEventListener('click', () => this.loadConversation(conv.id));

                // Delete button click
                const deleteBtn = item.querySelector('.conversation-delete');
                if (deleteBtn) {
                    deleteBtn.addEventListener('click', (e) => {
                        e.stopPropagation();
                        this.deleteConversation(conv.id);
                    });
                }

                list.appendChild(item);
            });

        } catch (error) {
            console.error('Error loading conversations:', error);
        }
    }

    async loadConversation(id) {
        try {
            const response = await fetch(`${this.apiBase}/conversations/${id}`);
            const data = await response.json();

            if (!data.success) return;

            this.currentConversationId = id;

            // Update UI
            document.getElementById('chatTitle').textContent = data.data.title;

            // Clear messages
            const chatMessages = document.getElementById('chatMessages');
            chatMessages.innerHTML = '';

            // Load messages
            data.data.messages.forEach(msg => {
                if (msg.role === 'user' || msg.role === 'assistant') {
                    chatMessages.appendChild(createMessageBubble(msg.role, msg.content, msg.timestamp));
                }
            });

            chatMessages.scrollTop = chatMessages.scrollHeight;

            // Update active state
            this.loadConversations();

        } catch (error) {
            console.error('Error loading conversation:', error);
        }
    }

    async deleteConversation(id) {
        if (!confirm('🗑️ Delete this conversation?')) return;

        try {
            const response = await fetch(`${this.apiBase}/chat/${id}`, { method: 'DELETE' });
            const data = await response.json();

            if (data.success) {
                showToast('✅ Conversation deleted', 'success');
                if (this.currentConversationId === id) {
                    this.newChat();
                } else {
                    this.loadConversations();
                }
            } else {
                throw new Error(data.message || 'Failed to delete');
            }
        } catch (error) {
            console.error('Delete error:', error);
            showToast(`❌ Error: ${error.message}`, 'error');
        }
    }

    newChat() {
        this.currentConversationId = null;
        document.getElementById('chatTitle').textContent = 'New Conversation';

        const chatMessages = document.getElementById('chatMessages');
        chatMessages.innerHTML = `
      <div class="welcome-screen">
        <div class="welcome-icon">🤖</div>
        <h2 class="welcome-title">Welcome to ChatAI</h2>
        <p class="welcome-subtitle">Your intelligent assistant with advanced capabilities</p>
        
        <div class="feature-grid">
          <div class="feature-card">
            <div class="feature-icon">💬</div>
            <h3>Natural Conversations</h3>
            <p>Context-aware responses with conversation memory</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">🔍</div>
            <h3>Vector Search</h3>
            <p>Upload files and search through your documents</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">🛠️</div>
            <h3>Function Calling</h3>
            <p>Automatic tool usage for calculations and data</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">📁</div>
            <h3>File Processing</h3>
            <p>Support for TXT, MD, JSON, CSV files</p>
          </div>
        </div>
      </div>
    `;

        // Update active state
        this.loadConversations();
        document.getElementById('chatInput').focus();
    }

    async handleFileUpload(file) {
        if (!file) return;

        // Get selected department
        const department = document.getElementById('departmentSelect').value || 'General';

        // Show progress modal
        this.showUploadProgress(file.name, file.size);

        let extractedText = null;

        try {
            // Stage 1: OCR for PDFs
            if (file.type === 'application/pdf') {
                try {
                    this.updateUploadStage('📄 Scanning PDF...', 10);
                    extractedText = await this.processPDF(file);
                    if (extractedText) {
                        this.updateUploadStage('✅ PDF text extracted', 30);
                    }
                } catch (e) {
                    console.error('Client-side PDF processing failed:', e);
                    this.updateUploadStage('⚠️ PDF scan failed, uploading...', 30);
                }
            }

            // Stage 2: OCR for Images
            if (file.type.startsWith('image/')) {
                try {
                    this.updateUploadStage('🖼️ Performing OCR...', 10);
                    extractedText = await this.processImage(file);
                    if (extractedText) {
                        this.updateUploadStage('✅ Image text extracted', 30);
                    }
                } catch (e) {
                    console.error('Client-side image OCR failed:', e);
                    this.updateUploadStage('⚠️ OCR failed, uploading...', 30);
                }
            }

            // Stage 3: Prepare upload
            this.updateUploadStage('📦 Preparing upload...', 35);
            const formData = new FormData();
            formData.append('file', file);
            formData.append('department', department);
            if (extractedText) {
                formData.append('extractedText', extractedText);
            }

            // Stage 4: Upload with progress
            this.updateUploadStage('⬆️ Uploading...', 40);
            const data = await this.uploadWithProgress(formData, file.size);

            if (!data.success) {
                throw new Error(data.message);
            }

            // Stage 5: Indexing
            this.updateUploadStage('🔍 Indexing document...', 95);
            await new Promise(resolve => setTimeout(resolve, 300));

            // Complete
            this.updateUploadStage('✅ Complete!', 100);
            await new Promise(resolve => setTimeout(resolve, 500));

            // Hide progress and show success
            this.hideUploadProgress();
            showToast(`✅ File uploaded: ${data.data.chunksCount} chunks indexed`, 'success');

            // Add file chip
            const uploadedFiles = document.getElementById('uploadedFiles');
            uploadedFiles.appendChild(createFileChip(data.data));

            // Clear input
            document.getElementById('fileInput').value = '';

            // Refresh stats
            await this.loadVectorStats();
            setTimeout(async () => await this.loadVectorStats(), 500);
            setTimeout(async () => await this.loadVectorStats(), 1000);

        } catch (error) {
            console.error('Error uploading file:', error);
            this.hideUploadProgress();
            showToast(`❌ Upload error: ${error.message}`, 'error');
        }
    }

    uploadWithProgress(formData, fileSize) {
        return new Promise((resolve, reject) => {
            const xhr = new XMLHttpRequest();

            xhr.upload.addEventListener('progress', (e) => {
                if (e.lengthComputable) {
                    // Progress from 40% to 90% during upload
                    const uploadPercent = Math.round((e.loaded / e.total) * 50) + 40;
                    const loadedMB = (e.loaded / (1024 * 1024)).toFixed(2);
                    const totalMB = (e.total / (1024 * 1024)).toFixed(2);

                    this.updateUploadProgress(uploadPercent, `${loadedMB} MB / ${totalMB} MB`);
                }
            });

            xhr.addEventListener('load', () => {
                if (xhr.status === 200) {
                    try {
                        resolve(JSON.parse(xhr.responseText));
                    } catch (e) {
                        reject(new Error('Invalid server response'));
                    }
                } else {
                    reject(new Error(`Upload failed with status ${xhr.status}`));
                }
            });

            xhr.addEventListener('error', () => reject(new Error('Network error during upload')));
            xhr.addEventListener('abort', () => reject(new Error('Upload cancelled')));

            xhr.open('POST', `${this.apiBase}/files/upload`);
            xhr.send(formData);
        });
    }

    showUploadProgress(filename, filesize) {
        const modal = document.getElementById('uploadProgressModal');
        const filenameEl = document.getElementById('uploadFilename');
        const sizeEl = document.getElementById('uploadProgressSize');

        const sizeMB = (filesize / (1024 * 1024)).toFixed(2);
        filenameEl.textContent = filename;
        sizeEl.textContent = `0 MB / ${sizeMB} MB`;

        modal.classList.add('active');
        setTimeout(() => modal.style.opacity = '1', 10);

        this.updateUploadProgress(0, `0 MB / ${sizeMB} MB`);
        this.updateUploadStage('📦 Preparing file...', 0);
    }

    updateUploadProgress(percent, sizeText) {
        const progressBar = document.getElementById('uploadProgressBar');
        const percentEl = document.getElementById('uploadProgressPercent');
        const sizeEl = document.getElementById('uploadProgressSize');

        progressBar.style.width = `${percent}%`;
        percentEl.textContent = `${percent}%`;
        if (sizeText) {
            sizeEl.textContent = sizeText;
        }
    }

    updateUploadStage(stage, percent) {
        const stageEl = document.getElementById('uploadProgressStage');
        stageEl.textContent = stage;
        if (percent !== undefined) {
            this.updateUploadProgress(percent, null);
        }
    }

    hideUploadProgress() {
        const modal = document.getElementById('uploadProgressModal');
        modal.style.opacity = '0';
        setTimeout(() => modal.classList.remove('active'), 300);
    }

    async processPDF(file) {
        const arrayBuffer = await file.arrayBuffer();
        const pdf = await pdfjsLib.getDocument({ data: arrayBuffer }).promise;
        let fullText = '';
        let usedOCR = false;

        // Iterate through pages
        for (let i = 1; i <= pdf.numPages; i++) {
            const page = await pdf.getPage(i);
            const textContent = await page.getTextContent();

            const pageText = textContent.items.map(item => item.str).join(' ');

            // Basic check: if meaningful text found, use it. If not, try OCR.
            if (pageText.length > 50) {
                fullText += pageText + '\n';
            } else {
                // Likely scanned, render to canvas and OCR
                usedOCR = true;
                showToast(`Performing OCR on page ${i}/${pdf.numPages}...`, 'info');

                const viewport = page.getViewport({ scale: 2.0 }); // Higher scale for better OCR
                const canvas = document.createElement('canvas');
                const context = canvas.getContext('2d');
                canvas.height = viewport.height;
                canvas.width = viewport.width;

                await page.render({ canvasContext: context, viewport: viewport }).promise;

                const { data: { text } } = await Tesseract.recognize(canvas, 'eng');
                fullText += text + '\n';
            }
        }

        if (usedOCR) {
            console.log('OCR was used for this document');
            fullText = `[OCR Extraction]\n${fullText}`;
        }

        return fullText;
    }

    async processImage(file) {
        try {
            showToast('Running OCR...', 'success');
            const { data: { text } } = await Tesseract.recognize(file, 'eng', {
                logger: m => {
                    if (m.status === 'recognizing text') {
                        showToast(`OCR Progress: ${Math.round(m.progress * 100)}%`, 'info');
                    }
                }
            });
            return text;
        } catch (error) {
            console.error('Image OCR failed:', error);
            throw error;
        }
    }

    async loadVectorStats() {
        try {
            // Show loading state
            const docCount = document.getElementById('docCount');
            const chunkCount = document.getElementById('chunkCount');
            docCount.textContent = '...';
            chunkCount.textContent = '...';
            docCount.style.opacity = '0.5';
            chunkCount.style.opacity = '0.5';

            // Add timestamp to prevent caching
            const timestamp = new Date().getTime();
            const response = await fetch(`${this.apiBase}/files?_t=${timestamp}`);
            const data = await response.json();

            if (!data.success) return;

            // Animate update
            docCount.style.opacity = '1';
            chunkCount.style.opacity = '1';
            docCount.textContent = data.data.stats.totalDocuments;
            chunkCount.textContent = data.data.stats.totalChunks;

        } catch (error) {
            console.error('Error loading vector stats:', error);
            document.getElementById('docCount').textContent = '0';
            document.getElementById('chunkCount').textContent = '0';
        }
    }

    setupKnowledgeBase() {
        const kbToggleBtn = document.getElementById('kbToggleBtn');
        const kbModal = document.getElementById('kbModal');
        const kbCloseBtn = document.getElementById('kbCloseBtn');
        const kbSearchInput = document.getElementById('kbSearchInput');

        // Open modal
        kbToggleBtn.addEventListener('click', () => {
            kbModal.classList.add('open');
            this.loadKBDocuments();
        });

        // Close modal
        kbCloseBtn.addEventListener('click', () => {
            kbModal.classList.remove('open');
        });

        // Close on backdrop click
        kbModal.addEventListener('click', (e) => {
            if (e.target === kbModal) {
                kbModal.classList.remove('open');
            }
        });

        // Search functionality
        let searchTimeout;
        kbSearchInput.addEventListener('input', (e) => {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                this.filterKBDocuments();
            }, 300);
        });

        // Category filter
        const kbCategoryFilter = document.getElementById('kbCategoryFilter');
        kbCategoryFilter.addEventListener('change', () => {
            this.filterKBDocuments();
        });
    }

    async loadKBDocuments() {
        try {
            const response = await fetch(`${this.apiBase}/files`);
            const data = await response.json();

            if (!data.success) return;

            const kbDocumentsList = document.getElementById('kbDocumentsList');

            if (data.data.files.length === 0) {
                kbDocumentsList.innerHTML = `
                    <div class="kb-empty">
                        <div class="kb-empty-icon">📚</div>
                        <p>No documents in Knowledge Base</p>
                        <p style="font-size: 0.875rem; margin-top: 8px;">Upload files to get started</p>
                    </div>
                `;
                return;
            }

            kbDocumentsList.innerHTML = data.data.files.map(file => this.createKBDocumentCard(file)).join('');

            // Add event listeners to action buttons
            document.querySelectorAll('.kb-action-btn.delete').forEach(btn => {
                btn.addEventListener('click', (e) => {
                    const fileId = e.target.closest('.kb-action-btn').dataset.fileId;
                    this.deleteKBDocument(fileId);
                });
            });

        } catch (error) {
            console.error('Error loading KB documents:', error);
        }
    }

    createKBDocumentCard(file) {
        const sizeKB = (file.size / 1024).toFixed(2);
        const uploadDate = new Date(file.uploadedAt).toLocaleDateString('th-TH', {
            day: 'numeric',
            month: 'short',
            year: 'numeric'
        });

        const departmentBadge = file.department ? `
            <span class="department-badge" data-dept="${file.department}">
                ${this.getDepartmentIcon(file.department)} ${file.department}
            </span>
        ` : '';

        return `
            <div class="kb-document-card" data-filename="${file.filename}" data-department="${file.department || 'General'}">
                <div class="kb-document-header">
                    <div class="kb-document-name">
                        ${file.filename}
                        ${departmentBadge}
                    </div>
                    <div class="kb-document-actions">
                        <button class="kb-action-btn delete" data-file-id="${file.id}" title="Delete">
                            🗑️
                        </button>
                    </div>
                </div>
                <div class="kb-document-meta">
                    <div class="kb-meta-item">
                        <span>📦</span>
                        <span>${file.chunksCount} chunks</span>
                    </div>
                    <div class="kb-meta-item">
                        <span>💾</span>
                        <span>${sizeKB} KB</span>
                    </div>
                    <div class="kb-meta-item">
                        <span>📅</span>
                        <span>${uploadDate}</span>
                    </div>
                </div>
            </div>
        `;
    }

    filterKBDocuments() {
        const cards = document.querySelectorAll('.kb-document-card');
        const searchQuery = document.getElementById('kbSearchInput').value.toLowerCase();
        const categoryFilter = document.getElementById('kbCategoryFilter').value;

        cards.forEach(card => {
            const filename = card.dataset.filename.toLowerCase();
            const department = card.dataset.department;

            const matchesSearch = filename.includes(searchQuery);
            const matchesCategory = !categoryFilter || department === categoryFilter;

            if (matchesSearch && matchesCategory) {
                card.style.display = '';
            } else {
                card.style.display = 'none';
            }
        });
    }

    getDepartmentIcon(department) {
        const icons = {
            'IT': '💻',
            'HR': '👥',
            'Finance': '💰',
            'Marketing': '📢',
            'Sales': '🎯',
            'Operations': '⚙️',
            'Legal': '⚖️',
            'General': '📋'
        };
        return icons[department] || '📁';
    }

    async deleteKBDocument(fileId) {
        if (!confirm('🗑️ ต้องการลบเอกสารนี้ใช่หรือไม่?')) {
            return;
        }

        try {
            showToast('🗑️ กำลังลบเอกสาร...', 'info');

            const response = await fetch(`${this.apiBase}/files/${fileId}`, {
                method: 'DELETE'
            });

            const data = await response.json();

            if (!data.success) {
                throw new Error(data.message);
            }

            showToast('✅ ลบเอกสารสำเร็จ', 'success');

            // Reload KB documents and stats immediately
            await this.loadKBDocuments();
            await this.loadVectorStats();

        } catch (error) {
            console.error('Error deleting document:', error);
            showToast(`❌ เกิดข้อผิดพลาด: ${error.message}`, 'error');
        }
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    new ChatApp();
});
