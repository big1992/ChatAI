// UI Components

/**
 * Create message bubble component
 */
function createMessageBubble(role, content, timestamp) {
    const message = document.createElement('div');
    message.className = `message ${role}`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = role === 'user' ? '👤' : '🤖';

    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';

    // Render Markdown for assistant messages
    if (role === 'assistant') {
        bubble.innerHTML = marked.parse(content);
        // Apply syntax highlighting to code blocks
        bubble.querySelectorAll('pre code').forEach((block) => {
            hljs.highlightElement(block);
        });
    } else {
        bubble.textContent = content;
    }

    const time = document.createElement('div');
    time.className = 'message-time';
    time.textContent = formatTime(timestamp);

    messageContent.appendChild(bubble);
    messageContent.appendChild(time);

    message.appendChild(avatar);
    message.appendChild(messageContent);

    return message;
}

/**
 * Create typing indicator
 */
function createTypingIndicator() {
    const message = document.createElement('div');
    message.className = 'message assistant';
    message.id = 'typingIndicator';

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = '🤖';

    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';

    const indicator = document.createElement('div');
    indicator.className = 'typing-indicator';
    indicator.innerHTML = '<div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div>';

    bubble.appendChild(indicator);
    messageContent.appendChild(bubble);
    message.appendChild(avatar);
    message.appendChild(messageContent);

    return message;
}

/**
 * Create function call display
 */
function createFunctionCallDisplay(functionCall) {
    const container = document.createElement('div');
    container.className = 'function-call';

    const name = document.createElement('div');
    name.className = 'function-name';
    name.textContent = `🛠️ ${functionCall.functionName}`;

    const result = document.createElement('div');
    result.className = 'function-result';
    result.textContent = JSON.stringify(functionCall.result, null, 2);

    container.appendChild(name);
    container.appendChild(result);

    return container;
}

/**
 * Create conversation item
 */
function createConversationItem(conversation) {
    const item = document.createElement('div');
    item.className = 'conversation-item';
    item.dataset.id = conversation.id;

    const content = document.createElement('div');
    content.className = 'conversation-content';

    const title = document.createElement('div');
    title.className = 'conversation-title';
    title.textContent = conversation.title;

    const time = document.createElement('div');
    time.className = 'conversation-time';
    time.textContent = formatTime(conversation.updatedAt);

    content.appendChild(title);
    content.appendChild(time);

    const deleteBtn = document.createElement('button');
    deleteBtn.className = 'conversation-delete';
    deleteBtn.innerHTML = '🗑️';
    deleteBtn.title = 'Delete Conversation';
    deleteBtn.onclick = (e) => {
        // Handled in app.js via delegation or directly here if we pass callback
        // But for now just adding the element
    };

    item.appendChild(content);
    item.appendChild(deleteBtn);

    return item;
}

/**
 * Create file chip
 */
function createFileChip(file) {
    const chip = document.createElement('div');
    chip.className = 'file-chip';

    const name = document.createElement('span');
    name.textContent = `📄 ${file.filename}`;

    const remove = document.createElement('button');
    remove.className = 'file-chip-remove';
    remove.textContent = '×';
    remove.onclick = () => chip.remove();

    chip.appendChild(name);
    chip.appendChild(remove);

    return chip;
}

/**
 * Show toast notification
 */
function showToast(message, type = 'success') {
    const container = document.getElementById('toastContainer');

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

/**
 * Format timestamp
 */
function formatTime(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = now - date;

    if (diff < 60000) return 'Just now';
    if (diff < 3600000) return `${Math.floor(diff / 60000)}m ago`;
    if (diff < 86400000) return `${Math.floor(diff / 3600000)}h ago`;

    return date.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * Auto-resize textarea
 */
function autoResizeTextarea(textarea) {
    textarea.style.height = 'auto';
    textarea.style.height = Math.min(textarea.scrollHeight, 150) + 'px';
}
