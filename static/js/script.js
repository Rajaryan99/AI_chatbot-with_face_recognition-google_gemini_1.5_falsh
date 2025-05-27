document.addEventListener('DOMContentLoaded', function() {
    const chatMessages = document.getElementById('chat-messages');
    const userInput = document.getElementById('user-input');
    const sendButton = document.getElementById('send-button');

    // Auto-resize textarea
    userInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = (this.scrollHeight) + 'px';
    });

    // Handle send message
    function sendMessage() {
        const message = userInput.value.trim();
        if (message === '') return;

        // Add user message to chat
        addMessage('user', message);
        userInput.value = '';
        userInput.style.height = 'auto';

        // Show typing indicator
        const typingIndicator = addTypingIndicator();

        // Send message to backend
        fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message })
        })
        .then(response => response.json())
        .then(data => {
            // Remove typing indicator
            typingIndicator.remove();

            if (data.status === 'success') {
                addMessage('assistant', data.response);
            } else {
                addMessage('assistant', 'Sorry, I encountered an error. Please try again.');
            }
        })
        .catch(error => {
            typingIndicator.remove();
            addMessage('assistant', 'Sorry, I encountered an error. Please try again.');
        });
    }

    function addMessage(role, content) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        
        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        
        // Check if content contains code and format it
        if (content.includes('```')) {
            const formattedContent = formatCodeBlocks(content);
            messageContent.innerHTML = formattedContent;
        } else {
            messageContent.textContent = content;
        }
        
        messageDiv.appendChild(messageContent);
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function formatCodeBlocks(content) {
        return content.replace(/```(\w+)?\n([\s\S]*?)```/g, (match, language, code) => {
            const formattedCode = hljs.highlight(code.trim(), {
                language: language || 'plaintext'
            }).value;
            return `<pre class="code-block"><code class="language-${language || 'plaintext'}">${formattedCode}</code></pre>`;
        });
    }

    function addTypingIndicator() {
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message assistant';
        typingDiv.innerHTML = `
            <div class="message-content">
                <div class="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        `;
        chatMessages.appendChild(typingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        return typingDiv;
    }

    // Event listeners
    sendButton.addEventListener('click', sendMessage);
    userInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // Add these new functions
    function initializeSuggestions() {
        const suggestions = document.querySelectorAll('.suggestion-chip');
        suggestions.forEach(suggestion => {
            suggestion.addEventListener('click', () => {
                userInput.value = suggestion.textContent;
                sendMessage();
            });
        });
    }

    function initializeActionButtons() {
        document.addEventListener('click', function(e) {
            if (e.target.closest('.action-button')) {
                const button = e.target.closest('.action-button');
                const messageContent = button.closest('.message-content');
                const text = messageContent.textContent.trim();

                if (button.title === 'Copy') {
                    navigator.clipboard.writeText(text);
                    showToast('Copied to clipboard!');
                } else if (button.title === 'Read Aloud') {
                    const utterance = new SpeechSynthesisUtterance(text);
                    window.speechSynthesis.speak(utterance);
                }
            }
        });
    }

    function showToast(message) {
        const toast = document.createElement('div');
        toast.className = 'toast';
        toast.textContent = message;
        document.body.appendChild(toast);
        setTimeout(() => toast.remove(), 3000);
    }

    function initializeThemeToggle() {
        const themeButton = document.querySelector('[title="Theme"]');
        themeButton.addEventListener('click', () => {
            document.body.classList.toggle('dark-theme');
        });
    }

    // Initialize all features
    initializeSuggestions();
    initializeActionButtons();
    initializeThemeToggle();
}); 