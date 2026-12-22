/**
 * RVFL Research & Clinical Assistant Chatbot Widget
 */

document.addEventListener('DOMContentLoaded', () => {
  const Chatbot = {
    isOpen: false,
    isSending: false,

    init() {
      this.fab = document.getElementById('chatbotFab');
      this.panel = document.getElementById('chatbotPanel');
      this.closeBtn = document.getElementById('btnCloseChatbot');
      this.clearBtn = document.getElementById('btnClearChatbot');
      this.messagesEl = document.getElementById('chatbotMessages');
      this.suggestionsEl = document.getElementById('chatbotSuggestions');
      this.form = document.getElementById('chatbotForm');
      this.input = document.getElementById('chatbotInput');

      if (!this.fab || !this.panel) return;

      this.fab.addEventListener('click', () => this.toggle());
      this.closeBtn?.addEventListener('click', () => this.toggle(false));
      this.clearBtn?.addEventListener('click', () => this.resetConversation());

      this.form?.addEventListener('submit', (e) => {
        e.preventDefault();
        const text = this.input?.value.trim();
        if (text) {
          this.sendMessage(text);
        }
      });

      this.resetConversation();
    },

    toggle(forceState = null) {
      this.isOpen = forceState !== null ? forceState : !this.isOpen;
      this.panel?.classList.toggle('open', this.isOpen);
      this.fab?.classList.toggle('active', this.isOpen);
      if (this.isOpen) {
        setTimeout(() => this.input?.focus(), 180);
      }
    },

    resetConversation() {
      if (!this.messagesEl) return;
      this.messagesEl.innerHTML = '';
      this.appendMessage(
        'bot',
        "Hello! I'm your **CardioBladd-RVFL Assistant**.\n\nAsk me about the **RVFL model**, **Heart Disease (98.54%)** or **Bladder Cancer (86.54%)** benchmarks, **clinical biomarkers**, or your **latest prediction**."
      );
      this.renderSuggestions([
        'Explain RVFL model',
        'Compare model accuracies',
        'Explain my last diagnosis',
        'Open Heart Prediction'
      ]);
    },

    escapeHtml(str) {
      return str
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');
    },

    formatMarkdown(text) {
      const escaped = this.escapeHtml(text || '');
      const lines = escaped.split('\n');
      let html = '';
      let inList = false;

      const inlineFormat = (line) =>
        line
          .replace(/`([^`]+)`/g, '<code>$1</code>')
          .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
          .replace(/\*([^*]+)\*/g, '<em>$1</em>');

      lines.forEach((rawLine) => {
        const line = rawLine.trim();
        if (line.startsWith('### ')) {
          if (inList) { html += '</ul>'; inList = false; }
          html += `<div class="chat-md-h3">${inlineFormat(line.slice(4))}</div>`;
        } else if (line.startsWith('- ')) {
          if (!inList) { html += '<ul class="chat-md-ul">'; inList = true; }
          html += `<li>${inlineFormat(line.slice(2))}</li>`;
        } else if (line === '') {
          if (inList) { html += '</ul>'; inList = false; }
          html += '<div class="chat-md-spacer"></div>';
        } else {
          if (inList) { html += '</ul>'; inList = false; }
          html += `<p>${inlineFormat(line)}</p>`;
        }
      });

      if (inList) html += '</ul>';
      return html;
    },

    appendMessage(sender, text) {
      if (!this.messagesEl) return;
      const wrapper = document.createElement('div');
      wrapper.className = `chat-msg ${sender}`;

      const timeStr = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
      const bodyHtml = sender === 'bot' ? this.formatMarkdown(text) : `<p>${this.escapeHtml(text)}</p>`;

      wrapper.innerHTML = `
        <div class="chat-bubble">
          ${bodyHtml}
          <span class="chat-time">${timeStr}</span>
        </div>
      `;
      this.messagesEl.appendChild(wrapper);
      this.messagesEl.scrollTop = this.messagesEl.scrollHeight;
    },

    showTyping() {
      if (!this.messagesEl) return null;
      const el = document.createElement('div');
      el.className = 'chat-msg bot typing-indicator';
      el.innerHTML = `
        <div class="chat-bubble">
          <span class="dot"></span><span class="dot"></span><span class="dot"></span>
        </div>
      `;
      this.messagesEl.appendChild(el);
      this.messagesEl.scrollTop = this.messagesEl.scrollHeight;
      return el;
    },

    renderSuggestions(list) {
      if (!this.suggestionsEl) return;
      if (!list || list.length === 0) {
        this.suggestionsEl.innerHTML = '';
        return;
      }
      this.suggestionsEl.innerHTML = list.map(s => `
        <button type="button" class="chat-chip">${this.escapeHtml(s)}</button>
      `).join('');

      this.suggestionsEl.querySelectorAll('.chat-chip').forEach(btn => {
        btn.addEventListener('click', () => {
          this.sendMessage(btn.textContent);
        });
      });
    },

    async sendMessage(text) {
      if (this.isSending || !text) return;
      this.isSending = true;

      if (this.input) this.input.value = '';
      this.appendMessage('user', text);
      this.renderSuggestions([]);

      const typingEl = this.showTyping();

      try {
        const context = {
          current_tab: window.App?.currentTab || 'home',
          current_disease: window.App?.currentDisease || 'heart',
          latest_diagnosis: window.App?.lastDiagnosisResult || null
        };

        const res = await ApiClient.sendChatMessage(text, context);
        typingEl?.remove();

        if (res && res.success) {
          this.appendMessage('bot', res.reply);
          this.renderSuggestions(res.suggestions || []);
          this.handleAction(res.action);
        } else {
          this.appendMessage('bot', 'Sorry, I encountered an error processing that question.');
        }
      } catch (err) {
        typingEl?.remove();
        this.appendMessage('bot', 'Could not reach the Flask chatbot API. Make sure the backend server is running.');
      } finally {
        this.isSending = false;
      }
    },

    handleAction(action) {
      if (!action || !window.App) return;
      if (action.type === 'switch_tab' && action.tab) {
        window.App.switchTab(action.tab);
      } else if (action.type === 'switch_prediction') {
        window.App.switchDisease(action.disease || 'heart');
        window.App.switchTab('prediction');
      }
    }
  };

  window.Chatbot = Chatbot;
  Chatbot.init();
});
