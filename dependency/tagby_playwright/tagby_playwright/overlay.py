"""브라우저 내 오버레이 UI를 위한 JavaScript 코드"""

OVERLAY_CSS = """
#network-monitor-overlay {
    position: fixed;
    top: 10px;
    right: 10px;
    width: 550px;
    max-height: 85vh;
    background: rgba(22, 22, 26, 0.98);
    border-radius: 12px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5);
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, monospace;
    font-size: 12px;
    color: #e0e0e0;
    z-index: 2147483647;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.1);
    display: flex;
    flex-direction: column;
}

#network-monitor-overlay.minimized {
    max-height: 44px;
    width: 220px;
}

#network-monitor-overlay.minimized #nm-body,
#network-monitor-overlay.minimized #nm-stats,
#network-monitor-overlay.minimized #nm-tabs,
#network-monitor-overlay.minimized #nm-detail {
    display: none;
}

#nm-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 14px;
    background: linear-gradient(135deg, rgba(79, 195, 247, 0.15), rgba(129, 199, 132, 0.1));
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    cursor: move;
    user-select: none;
    flex-shrink: 0;
}

#nm-header-title {
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 700;
    font-size: 13px;
    color: #4fc3f7;
}

#nm-header-controls {
    display: flex;
    gap: 6px;
}

#nm-header-controls button {
    background: rgba(255, 255, 255, 0.08);
    border: none;
    color: #888;
    cursor: pointer;
    padding: 5px 10px;
    border-radius: 6px;
    font-size: 12px;
    transition: all 0.2s;
}

#nm-header-controls button:hover {
    background: rgba(255, 255, 255, 0.15);
    color: #fff;
}

#nm-stats {
    display: flex;
    gap: 20px;
    padding: 8px 14px;
    background: rgba(0, 0, 0, 0.2);
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    font-size: 11px;
    flex-shrink: 0;
}

#nm-stats .stat {
    display: flex;
    align-items: center;
    gap: 6px;
}

#nm-stats .stat-label {
    color: #888;
}

#nm-stats .stat-value {
    color: #4fc3f7;
    font-weight: 700;
    font-size: 13px;
}

#nm-tabs {
    display: flex;
    background: rgba(0, 0, 0, 0.3);
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    flex-shrink: 0;
}

#nm-tabs button {
    flex: 1;
    background: none;
    border: none;
    color: #888;
    padding: 10px 16px;
    cursor: pointer;
    font-size: 11px;
    font-weight: 600;
    transition: all 0.2s;
    border-bottom: 2px solid transparent;
}

#nm-tabs button:hover {
    color: #ccc;
    background: rgba(255, 255, 255, 0.03);
}

#nm-tabs button.active {
    color: #4fc3f7;
    border-bottom-color: #4fc3f7;
    background: rgba(79, 195, 247, 0.08);
}

#nm-body {
    flex: 1;
    overflow-y: auto;
    min-height: 150px;
    max-height: 250px;
}

#nm-body::-webkit-scrollbar {
    width: 8px;
}

#nm-body::-webkit-scrollbar-track {
    background: rgba(0, 0, 0, 0.2);
}

#nm-body::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.15);
    border-radius: 4px;
}

#nm-body::-webkit-scrollbar-thumb:hover {
    background: rgba(255, 255, 255, 0.25);
}

.nm-request {
    display: grid;
    grid-template-columns: 55px 45px 1fr 60px 55px;
    align-items: center;
    padding: 10px 14px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
    cursor: pointer;
    transition: all 0.15s;
    gap: 8px;
}

.nm-request:hover {
    background: rgba(255, 255, 255, 0.04);
}

.nm-request.selected {
    background: rgba(79, 195, 247, 0.12);
    border-left: 3px solid #4fc3f7;
    padding-left: 11px;
}

.nm-request.has-response {
    border-left: 3px solid #81c784;
    padding-left: 11px;
}

.nm-request.selected.has-response {
    border-left: 3px solid #4fc3f7;
}

.nm-request .method {
    font-weight: 700;
    font-size: 10px;
    padding: 3px 6px;
    border-radius: 4px;
    text-align: center;
}

.nm-request .method.GET { background: rgba(129, 199, 132, 0.2); color: #81c784; }
.nm-request .method.POST { background: rgba(100, 181, 246, 0.2); color: #64b5f6; }
.nm-request .method.PUT { background: rgba(255, 183, 77, 0.2); color: #ffb74d; }
.nm-request .method.DELETE { background: rgba(229, 115, 115, 0.2); color: #e57373; }
.nm-request .method.PATCH { background: rgba(186, 104, 200, 0.2); color: #ba68c8; }
.nm-request .method.OPTIONS { background: rgba(158, 158, 158, 0.2); color: #9e9e9e; }

.nm-request .status {
    font-size: 11px;
    font-weight: 600;
    text-align: center;
}

.nm-request .status.s2xx { color: #81c784; }
.nm-request .status.s3xx { color: #ffb74d; }
.nm-request .status.s4xx { color: #e57373; }
.nm-request .status.s5xx { color: #ef5350; }
.nm-request .status.pending { color: #9e9e9e; }

.nm-request .endpoint {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    color: #ccc;
    font-size: 11px;
}

.nm-request .size {
    text-align: right;
    color: #888;
    font-size: 10px;
}

.nm-request .time {
    text-align: right;
    color: #888;
    font-size: 10px;
}

#nm-detail {
    border-top: 1px solid rgba(255, 255, 255, 0.1);
    background: rgba(15, 15, 18, 0.95);
    flex-shrink: 0;
    display: none;
    flex-direction: column;
    max-height: 45vh;
}

#nm-detail.visible {
    display: flex;
}

#nm-detail-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 14px;
    background: rgba(40, 40, 45, 0.9);
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    flex-shrink: 0;
}

#nm-detail-header .title {
    font-weight: 700;
    color: #4fc3f7;
    font-size: 12px;
}

#nm-detail-header .actions {
    display: flex;
    gap: 8px;
}

#nm-detail-header button {
    background: rgba(79, 195, 247, 0.15);
    border: 1px solid rgba(79, 195, 247, 0.3);
    color: #4fc3f7;
    cursor: pointer;
    padding: 5px 12px;
    border-radius: 6px;
    font-size: 10px;
    font-weight: 600;
    transition: all 0.2s;
}

#nm-detail-header button:hover {
    background: rgba(79, 195, 247, 0.25);
    border-color: rgba(79, 195, 247, 0.5);
}

#nm-detail-tabs {
    display: flex;
    background: rgba(30, 30, 35, 0.9);
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    flex-shrink: 0;
}

#nm-detail-tabs button {
    background: none;
    border: none;
    color: #888;
    padding: 8px 16px;
    cursor: pointer;
    font-size: 11px;
    font-weight: 600;
    transition: all 0.2s;
    border-bottom: 2px solid transparent;
}

#nm-detail-tabs button:hover {
    color: #ccc;
}

#nm-detail-tabs button.active {
    color: #81c784;
    border-bottom-color: #81c784;
}

#nm-detail-content {
    flex: 1;
    overflow-y: auto;
    padding: 12px 14px;
}

#nm-detail-content::-webkit-scrollbar {
    width: 8px;
}

#nm-detail-content::-webkit-scrollbar-track {
    background: rgba(0, 0, 0, 0.2);
}

#nm-detail-content::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.15);
    border-radius: 4px;
}

.detail-section {
    margin-bottom: 16px;
}

.detail-section:last-child {
    margin-bottom: 0;
}

.detail-section-title {
    color: #81c784;
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 8px;
    padding-bottom: 4px;
    border-bottom: 1px solid rgba(129, 199, 132, 0.2);
}

.detail-row {
    display: flex;
    margin-bottom: 6px;
    font-size: 11px;
}

.detail-row .label {
    color: #888;
    width: 80px;
    flex-shrink: 0;
}

.detail-row .value {
    color: #e0e0e0;
    word-break: break-all;
}

.detail-row .value.url {
    color: #4fc3f7;
}

.detail-row .value.success {
    color: #81c784;
}

.detail-row .value.error {
    color: #e57373;
}

.response-body {
    background: rgba(0, 0, 0, 0.4);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 8px;
    padding: 12px;
    font-family: 'SF Mono', 'Monaco', 'Menlo', monospace;
    font-size: 11px;
    line-height: 1.5;
    white-space: pre-wrap;
    word-break: break-all;
    max-height: 250px;
    overflow-y: auto;
    color: #b8d4e3;
}

.response-body::-webkit-scrollbar {
    width: 6px;
}

.response-body::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.1);
    border-radius: 3px;
}

.response-body .key {
    color: #ce9178;
}

.response-body .string {
    color: #6a9955;
}

.response-body .number {
    color: #b5cea8;
}

.response-body .boolean {
    color: #569cd6;
}

.response-body .null {
    color: #569cd6;
}

#nm-toast {
    position: fixed;
    bottom: 20px;
    left: 50%;
    transform: translateX(-50%) translateY(20px);
    background: linear-gradient(135deg, #4fc3f7, #81c784);
    color: #000;
    padding: 12px 24px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 700;
    z-index: 2147483648;
    opacity: 0;
    transition: all 0.3s ease;
    box-shadow: 0 4px 20px rgba(79, 195, 247, 0.4);
}

#nm-toast.visible {
    opacity: 1;
    transform: translateX(-50%) translateY(0);
}

.nm-empty {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 40px 20px;
    color: #666;
}

.nm-empty-icon {
    font-size: 32px;
    margin-bottom: 12px;
    opacity: 0.5;
}

.nm-empty-text {
    font-size: 12px;
}

/* Inspector Mode */
#nm-header-controls button.inspector-active {
    background: rgba(255, 152, 0, 0.3);
    color: #ffb74d;
    border: 1px solid rgba(255, 152, 0, 0.5);
}

.nm-inspector-highlight {
    outline: 2px solid #ff9800 !important;
    outline-offset: 2px !important;
    background-color: rgba(255, 152, 0, 0.1) !important;
    cursor: crosshair !important;
}

#nm-inspector-popup {
    position: fixed;
    z-index: 2147483646;
    background: rgba(22, 22, 26, 0.98);
    border: 1px solid rgba(255, 152, 0, 0.5);
    border-radius: 10px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5), 0 0 20px rgba(255, 152, 0, 0.2);
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, monospace;
    font-size: 11px;
    color: #e0e0e0;
    max-width: 400px;
    min-width: 280px;
    overflow: hidden;
    pointer-events: none;
    opacity: 0;
    transform: translateY(5px);
    transition: opacity 0.15s, transform 0.15s;
}

#nm-inspector-popup.visible {
    opacity: 1;
    transform: translateY(0);
    pointer-events: auto;
}

#nm-inspector-popup-header {
    padding: 10px 12px;
    background: linear-gradient(135deg, rgba(255, 152, 0, 0.2), rgba(255, 183, 77, 0.1));
    border-bottom: 1px solid rgba(255, 152, 0, 0.2);
    font-weight: 700;
    color: #ffb74d;
    display: flex;
    align-items: center;
    gap: 8px;
}

#nm-inspector-popup-content {
    padding: 12px;
    max-height: 300px;
    overflow-y: auto;
}

.nm-inspector-match {
    padding: 10px;
    margin-bottom: 8px;
    background: rgba(255, 255, 255, 0.03);
    border-radius: 6px;
    border-left: 3px solid #81c784;
    cursor: pointer;
    transition: background 0.15s;
    pointer-events: auto;
}

.nm-inspector-match:hover {
    background: rgba(255, 255, 255, 0.08);
}

.nm-inspector-match:last-child {
    margin-bottom: 0;
}

.nm-inspector-match-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
}

.nm-inspector-match-method {
    font-size: 9px;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 3px;
    background: rgba(129, 199, 132, 0.2);
    color: #81c784;
}

.nm-inspector-match-endpoint {
    color: #4fc3f7;
    font-size: 11px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.nm-inspector-match-info {
    font-size: 10px;
    color: #888;
}

.nm-inspector-match-score {
    font-size: 9px;
    color: #ffb74d;
    margin-left: auto;
}

.nm-inspector-match-preview {
    margin-top: 8px;
    padding: 8px;
    background: rgba(0, 0, 0, 0.3);
    border-radius: 4px;
    font-size: 10px;
    color: #9cdcfe;
    max-height: 60px;
    overflow: hidden;
    font-family: monospace;
}

.nm-inspector-no-match {
    text-align: center;
    color: #888;
    padding: 20px;
}

.nm-inspector-element-info {
    padding: 8px 12px;
    background: rgba(0, 0, 0, 0.2);
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    font-size: 10px;
    color: #888;
}

.nm-inspector-element-info code {
    color: #ce9178;
    background: rgba(0, 0, 0, 0.3);
    padding: 1px 4px;
    border-radius: 3px;
}
"""

OVERLAY_JS = """
(function() {
    // 이미 존재하면 제거
    const existing = document.getElementById('network-monitor-overlay');
    if (existing) existing.remove();
    
    const existingStyle = document.getElementById('nm-style');
    if (existingStyle) existingStyle.remove();
    
    const existingToast = document.getElementById('nm-toast');
    if (existingToast) existingToast.remove();
    
    // 스타일 주입
    const style = document.createElement('style');
    style.id = 'nm-style';
    style.textContent = `""" + OVERLAY_CSS.replace('\\', '\\\\').replace('`', '\\`').replace('\n', ' ') + """`;
    document.head.appendChild(style);
    
    // 오버레이 생성
    const overlay = document.createElement('div');
    overlay.id = 'network-monitor-overlay';
    overlay.innerHTML = `
        <div id="nm-header">
            <div id="nm-header-title">
                <span>🔍</span>
                <span>Network Monitor</span>
            </div>
            <div id="nm-header-controls">
                <button id="nm-btn-inspector" title="Inspector Mode - Hover elements to find data source">🎯</button>
                <button id="nm-btn-clear" title="Clear all">Clear</button>
                <button id="nm-btn-minimize" title="Minimize">−</button>
                <button id="nm-btn-close" title="Close">×</button>
            </div>
        </div>
        <div id="nm-stats">
            <div class="stat">
                <span class="stat-label">Total:</span>
                <span class="stat-value" id="nm-stat-count">0</span>
            </div>
            <div class="stat">
                <span class="stat-label">API:</span>
                <span class="stat-value" id="nm-stat-api">0</span>
            </div>
            <div class="stat">
                <span class="stat-label">With Response:</span>
                <span class="stat-value" id="nm-stat-response">0</span>
            </div>
        </div>
        <div id="nm-body">
            <div class="nm-empty">
                <div class="nm-empty-icon">📡</div>
                <div class="nm-empty-text">Waiting for network requests...</div>
            </div>
        </div>
        <div id="nm-detail">
            <div id="nm-detail-header">
                <span class="title">📋 Request Detail</span>
                <div class="actions">
                    <button id="nm-btn-copy-curl">📋 Copy cURL</button>
                    <button id="nm-btn-close-detail">Close</button>
                </div>
            </div>
            <div id="nm-detail-tabs">
                <button class="active" data-tab="response">Response</button>
                <button data-tab="headers">Headers</button>
                <button data-tab="curl">cURL</button>
            </div>
            <div id="nm-detail-content"></div>
        </div>
    `;
    document.body.appendChild(overlay);
    
    // 토스트 생성
    const toast = document.createElement('div');
    toast.id = 'nm-toast';
    document.body.appendChild(toast);
    
    // 드래그 기능
    let isDragging = false;
    let dragOffset = { x: 0, y: 0 };
    
    const header = document.getElementById('nm-header');
    header.addEventListener('mousedown', (e) => {
        if (e.target.tagName === 'BUTTON') return;
        isDragging = true;
        const rect = overlay.getBoundingClientRect();
        dragOffset = {
            x: e.clientX - rect.left,
            y: e.clientY - rect.top
        };
        overlay.style.transition = 'none';
    });
    
    document.addEventListener('mousemove', (e) => {
        if (!isDragging) return;
        const x = Math.max(0, Math.min(window.innerWidth - overlay.offsetWidth, e.clientX - dragOffset.x));
        const y = Math.max(0, Math.min(window.innerHeight - overlay.offsetHeight, e.clientY - dragOffset.y));
        overlay.style.left = x + 'px';
        overlay.style.top = y + 'px';
        overlay.style.right = 'auto';
    });
    
    document.addEventListener('mouseup', () => {
        isDragging = false;
        overlay.style.transition = '';
    });
    
    // 버튼 이벤트
    document.getElementById('nm-btn-minimize').addEventListener('click', () => {
        overlay.classList.toggle('minimized');
        const btn = document.getElementById('nm-btn-minimize');
        btn.textContent = overlay.classList.contains('minimized') ? '+' : '−';
    });
    
    document.getElementById('nm-btn-close').addEventListener('click', () => {
        overlay.style.display = 'none';
    });
    
    document.getElementById('nm-btn-clear').addEventListener('click', () => {
        window.__nm_requests = [];
        const body = document.getElementById('nm-body');
        body.innerHTML = '<div class="nm-empty"><div class="nm-empty-icon">📡</div><div class="nm-empty-text">Waiting for network requests...</div></div>';
        document.getElementById('nm-stat-count').textContent = '0';
        document.getElementById('nm-stat-api').textContent = '0';
        document.getElementById('nm-stat-response').textContent = '0';
        document.getElementById('nm-detail').classList.remove('visible');
    });
    
    document.getElementById('nm-btn-close-detail').addEventListener('click', () => {
        document.getElementById('nm-detail').classList.remove('visible');
        document.querySelectorAll('.nm-request').forEach(el => el.classList.remove('selected'));
    });
    
    // 요청 저장소
    window.__nm_requests = [];
    window.__nm_selected = null;
    window.__nm_currentTab = 'response';
    
    // 토스트 표시
    window.__nm_showToast = function(message) {
        const toast = document.getElementById('nm-toast');
        toast.textContent = message;
        toast.classList.add('visible');
        setTimeout(() => toast.classList.remove('visible'), 2000);
    };
    
    // JSON 구문 강조
    window.__nm_highlightJson = function(json) {
        if (typeof json !== 'string') {
            json = JSON.stringify(json, null, 2);
        }
        return json
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/("(\\u[a-zA-Z0-9]{4}|\\[^u]|[^\\"])*"(\s*:)?)/g, function(match) {
                let cls = 'string';
                if (/:$/.test(match)) {
                    cls = 'key';
                    match = match.slice(0, -1) + '<span style="color:#e0e0e0">:</span>';
                }
                return '<span class="' + cls + '">' + match + '</span>';
            })
            .replace(/\b(true|false)\b/g, '<span class="boolean">$1</span>')
            .replace(/\b(null)\b/g, '<span class="null">$1</span>')
            .replace(/\b(-?\d+\.?\d*)\b/g, '<span class="number">$1</span>');
    };
    
    // 상세 탭 표시
    window.__nm_showDetailTab = function(tab) {
        window.__nm_currentTab = tab;
        document.querySelectorAll('#nm-detail-tabs button').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.tab === tab);
        });
        window.__nm_renderDetail();
    };
    
    // 상세 정보 렌더링
    window.__nm_renderDetail = function() {
        const request = window.__nm_selected;
        if (!request) return;
        
        const content = document.getElementById('nm-detail-content');
        const tab = window.__nm_currentTab;
        
        if (tab === 'response') {
            let responseHtml = '';
            
            // 기본 정보
            responseHtml += '<div class="detail-section">';
            responseHtml += '<div class="detail-section-title">Request Info</div>';
            responseHtml += '<div class="detail-row"><span class="label">URL</span><span class="value url">' + request.url + '</span></div>';
            responseHtml += '<div class="detail-row"><span class="label">Method</span><span class="value">' + request.method + '</span></div>';
            responseHtml += '<div class="detail-row"><span class="label">Status</span><span class="value ' + (request.status && request.status < 400 ? 'success' : 'error') + '">' + (request.status || 'Pending') + '</span></div>';
            responseHtml += '<div class="detail-row"><span class="label">Time</span><span class="value">' + (request.time ? request.time.toFixed(2) + ' ms' : 'Pending') + '</span></div>';
            responseHtml += '<div class="detail-row"><span class="label">Size</span><span class="value">' + (request.size || '0 B') + '</span></div>';
            responseHtml += '</div>';
            
            // 응답 바디
            if (request.responseBody) {
                responseHtml += '<div class="detail-section">';
                responseHtml += '<div class="detail-section-title">Response Body</div>';
                let bodyStr = '';
                try {
                    if (typeof request.responseBody === 'object') {
                        bodyStr = window.__nm_highlightJson(request.responseBody);
                    } else {
                        bodyStr = String(request.responseBody).replace(/</g, '&lt;').replace(/>/g, '&gt;');
                    }
                } catch(e) {
                    bodyStr = String(request.responseBody);
                }
                responseHtml += '<div class="response-body">' + bodyStr + '</div>';
                responseHtml += '</div>';
            } else {
                responseHtml += '<div class="detail-section">';
                responseHtml += '<div class="detail-section-title">Response Body</div>';
                responseHtml += '<div class="response-body" style="color:#888;text-align:center;padding:20px;">No response body available</div>';
                responseHtml += '</div>';
            }
            
            content.innerHTML = responseHtml;
        } else if (tab === 'headers') {
            let headersHtml = '<div class="detail-section">';
            headersHtml += '<div class="detail-section-title">Request Headers</div>';
            if (request.requestHeaders && Object.keys(request.requestHeaders).length > 0) {
                for (const [key, value] of Object.entries(request.requestHeaders)) {
                    headersHtml += '<div class="detail-row"><span class="label" style="width:150px;color:#ce9178">' + key + '</span><span class="value" style="color:#9cdcfe">' + value + '</span></div>';
                }
            } else {
                headersHtml += '<div style="color:#888">No headers captured</div>';
            }
            headersHtml += '</div>';
            
            headersHtml += '<div class="detail-section">';
            headersHtml += '<div class="detail-section-title">Response Headers</div>';
            if (request.responseHeaders && Object.keys(request.responseHeaders).length > 0) {
                for (const [key, value] of Object.entries(request.responseHeaders)) {
                    headersHtml += '<div class="detail-row"><span class="label" style="width:150px;color:#ce9178">' + key + '</span><span class="value" style="color:#9cdcfe">' + value + '</span></div>';
                }
            } else {
                headersHtml += '<div style="color:#888">No headers captured</div>';
            }
            headersHtml += '</div>';
            
            content.innerHTML = headersHtml;
        } else if (tab === 'curl') {
            content.innerHTML = '<div class="detail-section"><div class="detail-section-title">cURL Command</div><div class="response-body" style="color:#dcdcaa">' + (request.curl || 'No cURL available').replace(/</g, '&lt;').replace(/>/g, '&gt;') + '</div></div>';
        }
    };
    
    // 상세 탭 이벤트
    document.querySelectorAll('#nm-detail-tabs button').forEach(btn => {
        btn.addEventListener('click', () => {
            window.__nm_showDetailTab(btn.dataset.tab);
        });
    });
    
    // cURL 복사
    document.getElementById('nm-btn-copy-curl').addEventListener('click', () => {
        if (window.__nm_selected && window.__nm_selected.curl) {
            navigator.clipboard.writeText(window.__nm_selected.curl).then(() => {
                window.__nm_showToast('✓ cURL copied to clipboard!');
            }).catch(() => {
                window.__nm_showToast('Failed to copy');
            });
        }
    });
    
    // 통계 업데이트
    window.__nm_updateStats = function() {
        document.getElementById('nm-stat-count').textContent = window.__nm_requests.length;
        const apiCount = window.__nm_requests.filter(r => r.isApi).length;
        document.getElementById('nm-stat-api').textContent = apiCount;
        const responseCount = window.__nm_requests.filter(r => r.responseBody).length;
        document.getElementById('nm-stat-response').textContent = responseCount;
    };
    
    // 요청 추가 함수
    window.__nm_addRequest = function(request) {
        // Empty 메시지 제거
        const emptyMsg = document.querySelector('.nm-empty');
        if (emptyMsg) emptyMsg.remove();
        
        window.__nm_requests.push(request);
        
        const body = document.getElementById('nm-body');
        const div = document.createElement('div');
        div.className = 'nm-request';
        div.dataset.index = window.__nm_requests.length - 1;
        div.dataset.url = request.url;
        
        const statusClass = request.status ? 
            (request.status < 300 ? 's2xx' : request.status < 400 ? 's3xx' : request.status < 500 ? 's4xx' : 's5xx') 
            : 'pending';
        
        div.innerHTML = 
            '<span class="method ' + request.method + '">' + request.method + '</span>' +
            '<span class="status ' + statusClass + '">' + (request.status || '···') + '</span>' +
            '<span class="endpoint" title="' + request.url + '">' + request.endpoint + '</span>' +
            '<span class="size">' + (request.size || '-') + '</span>' +
            '<span class="time">' + (request.time ? request.time.toFixed(0) + 'ms' : '···') + '</span>';
        
        div.addEventListener('click', () => {
            document.querySelectorAll('.nm-request').forEach(el => el.classList.remove('selected'));
            div.classList.add('selected');
            
            window.__nm_selected = window.__nm_requests[parseInt(div.dataset.index)];
            window.__nm_currentTab = 'response';
            document.querySelectorAll('#nm-detail-tabs button').forEach(btn => {
                btn.classList.toggle('active', btn.dataset.tab === 'response');
            });
            window.__nm_renderDetail();
            document.getElementById('nm-detail').classList.add('visible');
        });
        
        body.appendChild(div);
        body.scrollTop = body.scrollHeight;
        
        window.__nm_updateStats();
    };
    
    // 요청 업데이트 함수 (응답 받았을 때)
    window.__nm_updateRequest = function(url, updates) {
        const index = window.__nm_requests.findIndex(r => r.url === url);
        if (index === -1) return;
        
        Object.assign(window.__nm_requests[index], updates);
        
        const div = document.querySelector('.nm-request[data-url="' + CSS.escape(url) + '"]');
        if (div) {
            const request = window.__nm_requests[index];
            const statusClass = request.status ? 
                (request.status < 300 ? 's2xx' : request.status < 400 ? 's3xx' : request.status < 500 ? 's4xx' : 's5xx') 
                : 'pending';
            
            // 응답 있으면 표시
            if (request.responseBody) {
                div.classList.add('has-response');
            }
            
            div.innerHTML = 
                '<span class="method ' + request.method + '">' + request.method + '</span>' +
                '<span class="status ' + statusClass + '">' + (request.status || '···') + '</span>' +
                '<span class="endpoint" title="' + request.url + '">' + request.endpoint + '</span>' +
                '<span class="size">' + (request.size || '-') + '</span>' +
                '<span class="time">' + (request.time ? request.time.toFixed(0) + 'ms' : '···') + '</span>';
            
            // 현재 선택된 요청이면 상세 정보도 업데이트
            if (window.__nm_selected && window.__nm_selected.url === url) {
                window.__nm_selected = request;
                window.__nm_renderDetail();
            }
        }
        
        window.__nm_updateStats();
    };
    
    // ==========================================
    // Inspector Mode
    // ==========================================
    
    window.__nm_inspectorMode = false;
    window.__nm_inspectorTarget = null;
    
    // Inspector 팝업 생성
    const inspectorPopup = document.createElement('div');
    inspectorPopup.id = 'nm-inspector-popup';
    inspectorPopup.innerHTML = '<div id="nm-inspector-popup-header">🎯 Data Source</div><div id="nm-inspector-popup-content"></div>';
    document.body.appendChild(inspectorPopup);
    
    // Inspector 버튼 이벤트
    document.getElementById('nm-btn-inspector').addEventListener('click', () => {
        window.__nm_inspectorMode = !window.__nm_inspectorMode;
        const btn = document.getElementById('nm-btn-inspector');
        btn.classList.toggle('inspector-active', window.__nm_inspectorMode);
        
        if (window.__nm_inspectorMode) {
            window.__nm_showToast('🎯 Inspector Mode ON - Hover elements to find data source');
            document.body.style.cursor = 'crosshair';
        } else {
            window.__nm_showToast('Inspector Mode OFF');
            document.body.style.cursor = '';
            inspectorPopup.classList.remove('visible');
            if (window.__nm_inspectorTarget) {
                window.__nm_inspectorTarget.classList.remove('nm-inspector-highlight');
                window.__nm_inspectorTarget = null;
            }
        }
    });
    
    // 요소의 텍스트 콘텐츠 추출
    window.__nm_getElementText = function(el) {
        const texts = new Set();
        
        // 직접 텍스트
        const directText = el.innerText || el.textContent || '';
        if (directText.trim()) {
            // 공백으로 분리하고 2글자 이상인 것만
            directText.trim().split(/\s+/).forEach(t => {
                if (t.length >= 2) texts.add(t);
            });
        }
        
        // 속성값 (src, href, data-* 등)
        const attrs = ['src', 'href', 'alt', 'title', 'data-id', 'data-name', 'data-value', 
                       'value', 'placeholder', 'aria-label', 'name', 'id'];
        attrs.forEach(attr => {
            const val = el.getAttribute(attr);
            if (val && val.length >= 2) texts.add(val);
        });
        
        // data-* 속성 전체 검색
        Array.from(el.attributes || []).forEach(attr => {
            if (attr.name.startsWith('data-') && attr.value && attr.value.length >= 2) {
                texts.add(attr.value);
            }
        });
        
        // 이미지 URL에서 ID/이름 추출
        const bgImage = window.getComputedStyle(el).backgroundImage;
        if (bgImage && bgImage !== 'none') {
            const urlMatch = bgImage.match(/url\(['"]?([^'"]+)['"]?\)/);
            if (urlMatch) {
                texts.add(urlMatch[1]);
                // URL에서 파일명이나 ID 추출
                const pathParts = urlMatch[1].split('/');
                const lastPart = pathParts[pathParts.length - 1];
                if (lastPart) texts.add(lastPart.split('.')[0]);
            }
        }
        
        // 부모 요소에서도 텍스트 추출 (1단계만)
        if (el.parentElement && el.parentElement.tagName !== 'BODY') {
            const parentText = el.parentElement.innerText || '';
            parentText.trim().split(/\s+/).slice(0, 5).forEach(t => {
                if (t.length >= 3) texts.add(t);
            });
        }
        
        // 자식 요소들의 텍스트도 추출
        el.querySelectorAll('*').forEach(child => {
            const childText = child.innerText || child.textContent || '';
            if (childText.trim() && childText.length < 100) {
                childText.trim().split(/\s+/).forEach(t => {
                    if (t.length >= 2) texts.add(t);
                });
            }
        });
        
        return Array.from(texts).slice(0, 30);
    };
    
    // JSON 객체에서 값 추출 (재귀, 개선된 버전)
    window.__nm_extractValues = function(obj, values = [], depth = 0) {
        if (depth > 6) return values;  // 5 -> 6 (깊이 증가)

        if (obj === null || obj === undefined) return values;

        if (typeof obj === 'string') {
            // 길이 제한 완화: 1 이상, 200 이하
            if (obj.length >= 1 && obj.length < 200) {
                values.push(obj);
            }
        } else if (typeof obj === 'number') {
            values.push(String(obj));
        } else if (typeof obj === 'boolean') {
            values.push(String(obj));  // boolean도 추가
        } else if (Array.isArray(obj)) {
            obj.slice(0, 30).forEach(item => window.__nm_extractValues(item, values, depth + 1));  // 20 -> 30
        } else if (typeof obj === 'object') {
            Object.entries(obj).slice(0, 50).forEach(([key, val]) => {  // 30 -> 50
                // 값 추가
                if (typeof val === 'string' && val.length >= 1 && val.length < 200) {
                    values.push(val);
                } else if (typeof val === 'number' || typeof val === 'boolean') {
                    values.push(String(val));
                } else {
                    window.__nm_extractValues(val, values, depth + 1);
                }
            });
        }

        return values;
    };
    
    // 텍스트 매칭 스코어 계산 (개선된 버전)
    window.__nm_calculateMatchScore = function(elementTexts, responseValues) {
        if (!elementTexts.length || !responseValues.length) return 0;

        let matches = 0;
        let totalWeight = 0;

        elementTexts.forEach(text => {
            // 정규화: 소문자, 공백 제거
            const textLower = text.toLowerCase().trim();
            const textNormalized = textLower.replace(/\s+/g, ' ');

            // 너무 짧은 텍스트는 스킵 (노이즈 방지)
            if (textNormalized.length < 2) return;

            responseValues.forEach(value => {
                const valueLower = String(value).toLowerCase().trim();
                const valueNormalized = valueLower.replace(/\s+/g, ' ');

                // 1. 완전 일치 (가장 높은 점수)
                if (textNormalized === valueNormalized) {
                    matches += 15;
                }
                // 2. 정확한 포함 관계
                else if (valueNormalized.includes(textNormalized)) {
                    matches += 10;
                }
                else if (textNormalized.includes(valueNormalized)) {
                    matches += 8;
                }
                // 3. 숫자 일치 (ID, 가격 등)
                else {
                    // 텍스트에서 숫자 추출
                    const textNumbers = textNormalized.match(/\d+/g);
                    const valueNumbers = valueNormalized.match(/\d+/g);

                    if (textNumbers && valueNumbers) {
                        textNumbers.forEach(tNum => {
                            if (valueNumbers.includes(tNum)) {
                                // 숫자 길이에 따라 점수 차등
                                if (tNum.length >= 4) {
                                    matches += 12;  // 긴 숫자는 고유성 높음
                                } else if (tNum.length >= 2) {
                                    matches += 6;
                                }
                            }
                        });
                    }
                }

                // 4. 단어 단위 일치 (부분 매칭)
                const textWords = textNormalized.split(/\s+/).filter(w => w.length > 2);
                const valueWords = valueNormalized.split(/\s+/).filter(w => w.length > 2);

                textWords.forEach(tw => {
                    valueWords.forEach(vw => {
                        if (tw === vw) {
                            matches += 3;
                        } else if (tw.length > 3 && vw.includes(tw)) {
                            matches += 2;
                        } else if (vw.length > 3 && tw.includes(vw)) {
                            matches += 2;
                        }
                    });
                });
            });

            totalWeight += 1;
        });

        // 정규화된 점수 (0-100)
        return totalWeight > 0 ? Math.min(100, (matches / totalWeight) * 5) : 0;
    };
    
    // API 응답과 요소 매칭 (개선된 디버깅)
    window.__nm_findMatchingRequests = function(elementTexts) {
        const matches = [];

        // 디버그: 상세 요청 정보
        const totalRequests = window.__nm_requests.length;
        const requestsWithBody = window.__nm_requests.filter(r => r.responseBody).length;
        const apiRequests = window.__nm_requests.filter(r => r.isApi).length;

        console.log('[Inspector] Analysis:', {
            totalRequests,
            requestsWithBody,
            apiRequests,
            elementTexts: elementTexts.slice(0, 5)
        });

        // 매칭 시도 로그
        const debugInfo = [];

        window.__nm_requests.forEach((request, index) => {
            // responseBody가 있으면 검색
            if (!request.responseBody) {
                debugInfo.push({
                    index,
                    url: request.url.substring(0, 50),
                    reason: 'No response body'
                });
                return;
            }

            try {
                const responseValues = window.__nm_extractValues(request.responseBody);

                if (responseValues.length === 0) {
                    debugInfo.push({
                        index,
                        url: request.url.substring(0, 50),
                        reason: 'No extractable values'
                    });
                    return;
                }

                const score = window.__nm_calculateMatchScore(elementTexts, responseValues);

                // 디버그: 모든 요청의 스코어 로그
                if (score > 0 || index < 5) {  // 상위 5개 또는 매칭된 것
                    console.log('[Inspector] Request ' + index + ': score=' + score.toFixed(1) + ', url=' + request.url.substring(0, 40));
                }

                // 스코어가 0보다 크면 후보로 추가
                if (score > 0) {
                    // 매칭된 값 찾기
                    let matchedValue = '';
                    let matchDetails = [];

                    elementTexts.forEach(text => {
                        if (text.length < 2) return;
                        responseValues.forEach(value => {
                            const valStr = String(value).toLowerCase().trim();
                            const textLower = text.toLowerCase().trim();
                            if (valStr.includes(textLower) || textLower.includes(valStr)) {
                                if (!matchedValue || value.length < matchedValue.length) {
                                    matchedValue = String(value);
                                }
                                matchDetails.push({
                                    text: text.substring(0, 20),
                                    value: String(value).substring(0, 20)
                                });
                            }
                        });
                    });

                    matches.push({
                        request,
                        index,
                        score,
                        matchedValue: matchedValue ? matchedValue.substring(0, 50) : '',
                        matchDetails: matchDetails.slice(0, 3),
                        totalValues: responseValues.length
                    });
                } else {
                    debugInfo.push({
                        index,
                        url: request.url.substring(0, 50),
                        reason: 'Score too low',
                        score: score.toFixed(1),
                        valueCount: responseValues.length
                    });
                }
            } catch (e) {
                console.error('[Inspector] Error processing request:', e);
                debugInfo.push({
                    index,
                    url: request.url.substring(0, 50),
                    reason: 'Processing error: ' + e.message
                });
            }
        });

        // 스코어 순 정렬
        matches.sort((a, b) => b.score - a.score);

        console.log('[Inspector] Found matches:', matches.length);
        if (matches.length === 0 && debugInfo.length > 0) {
            // 상세 rejection 이유 출력
            debugInfo.slice(0, 5).forEach((info, i) => {
                console.log('[Inspector] Rejection ' + i + ': ' + info.reason + ' | url=' + info.url);
            });
        }

        return matches.slice(0, 5);
    };
    
    // Inspector 팝업 표시
    window.__nm_showInspectorPopup = function(el, x, y) {
        const elementTexts = window.__nm_getElementText(el);
        const matches = window.__nm_findMatchingRequests(elementTexts);
        
        const content = document.getElementById('nm-inspector-popup-content');
        const header = document.getElementById('nm-inspector-popup-header');
        
        // 요소 정보
        const tagInfo = el.tagName.toLowerCase() + 
            (el.className ? '.' + el.className.split(' ')[0] : '') +
            (el.id ? '#' + el.id : '');
        
        header.innerHTML = '🎯 Data Source <span style="font-weight:400;font-size:10px;color:#888;margin-left:auto;">for ' + tagInfo.substring(0, 30) + '</span>';
        
        if (matches.length > 0) {
            let html = '<div class="nm-inspector-element-info">Element text: <code>' + 
                elementTexts.slice(0, 3).join(', ').substring(0, 50) + '</code></div>';
            
            matches.forEach(match => {
                let preview = '';
                if (match.request.responseBody) {
                    try {
                        preview = JSON.stringify(match.request.responseBody).substring(0, 100);
                    } catch(e) {
                        preview = String(match.request.responseBody).substring(0, 100);
                    }
                }
                
                html += '<div class="nm-inspector-match" data-index="' + match.index + '">' +
                    '<div class="nm-inspector-match-header">' +
                        '<span class="nm-inspector-match-method">' + match.request.method + '</span>' +
                        '<span class="nm-inspector-match-endpoint">' + match.request.endpoint + '</span>' +
                        '<span class="nm-inspector-match-score">' + Math.round(match.score) + '%</span>' +
                    '</div>' +
                    '<div class="nm-inspector-match-info">' +
                        'Status: ' + match.request.status + ' | ' + (match.request.size || '-') + 
                        (match.matchedValue ? ' | Matched: "' + match.matchedValue + '"' : '') +
                    '</div>' +
                    '<div class="nm-inspector-match-preview">' + preview.replace(/</g, '&lt;').replace(/>/g, '&gt;') + '...</div>' +
                '</div>';
            });
            
            content.innerHTML = html;
            
            // 클릭 이벤트 추가
            content.querySelectorAll('.nm-inspector-match').forEach(matchEl => {
                matchEl.addEventListener('click', () => {
                    const idx = parseInt(matchEl.dataset.index);
                    const request = window.__nm_requests[idx];
                    if (request) {
                        window.__nm_selected = request;
                        window.__nm_currentTab = 'response';
                        document.querySelectorAll('#nm-detail-tabs button').forEach(btn => {
                            btn.classList.toggle('active', btn.dataset.tab === 'response');
                        });
                        window.__nm_renderDetail();
                        document.getElementById('nm-detail').classList.add('visible');
                        
                        // 요청 목록에서 선택 표시
                        document.querySelectorAll('.nm-request').forEach(el => el.classList.remove('selected'));
                        const reqEl = document.querySelector('.nm-request[data-index="' + idx + '"]');
                        if (reqEl) reqEl.classList.add('selected');
                    }
                });
            });
        } else {
            // 개선된 디버그 정보
            const totalRequests = window.__nm_requests.length;
            const requestsWithBody = window.__nm_requests.filter(r => r.responseBody).length;
            const apiRequests = window.__nm_requests.filter(r => r.isApi).length;

            const debugInfo =
                '<div style="font-size:10px;color:#999;margin:10px 0;text-align:left;">' +
                '<b>Debug Info:</b><br>' +
                '• Total requests: ' + totalRequests + '<br>' +
                '• With response body: ' + requestsWithBody + '<br>' +
                '• Marked as API: ' + apiRequests + '<br>' +
                '• Element texts found: ' + elementTexts.length + '<br>' +
                (elementTexts.length > 0 ? '• Texts: ' + elementTexts.slice(0, 5).join(', ').substring(0, 80) : '') +
                '</div>';

            content.innerHTML = '<div class="nm-inspector-no-match">' +
                '<div style="font-size:20px;margin-bottom:8px;">🔍</div>' +
                '<div style="margin-bottom:10px;">No matching API found</div>' +
                debugInfo +
                '<div style="font-size:10px;color:#666;margin-top:10px;">Tip: Try hovering over elements with visible text content.<br>Check console for detailed debug logs.</div>' +
                '</div>';
        }
        
        // 위치 계산
        const popupWidth = 350;
        const popupHeight = 250;
        
        let left = x + 15;
        let top = y + 15;
        
        // 화면 밖으로 나가지 않도록
        if (left + popupWidth > window.innerWidth) {
            left = x - popupWidth - 15;
        }
        if (top + popupHeight > window.innerHeight) {
            top = window.innerHeight - popupHeight - 20;
        }
        
        inspectorPopup.style.left = left + 'px';
        inspectorPopup.style.top = top + 'px';
        inspectorPopup.classList.add('visible');
    };
    
    // 마우스 이동 핸들러 (Inspector 모드)
    document.addEventListener('mousemove', (e) => {
        if (!window.__nm_inspectorMode) return;
        
        // 오버레이나 팝업 위면 무시
        if (e.target.closest('#network-monitor-overlay') || 
            e.target.closest('#nm-inspector-popup') ||
            e.target.closest('#nm-toast')) {
            return;
        }
        
        const el = e.target;
        
        // 이전 타겟 하이라이트 제거
        if (window.__nm_inspectorTarget && window.__nm_inspectorTarget !== el) {
            window.__nm_inspectorTarget.classList.remove('nm-inspector-highlight');
        }
        
        // 새 타겟 하이라이트
        el.classList.add('nm-inspector-highlight');
        window.__nm_inspectorTarget = el;
        
        // 팝업 표시
        window.__nm_showInspectorPopup(el, e.clientX, e.clientY);
    });
    
    // 클릭 핸들러 (Inspector 모드)
    document.addEventListener('click', (e) => {
        if (!window.__nm_inspectorMode) return;
        
        if (e.target.closest('#network-monitor-overlay') || 
            e.target.closest('#nm-inspector-popup')) {
            return;
        }
        
        e.preventDefault();
        e.stopPropagation();
    }, true);
    
    // ESC 키로 Inspector 모드 종료
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && window.__nm_inspectorMode) {
            document.getElementById('nm-btn-inspector').click();
        }
    });
    
    console.log('[Network Monitor] Overlay initialized v3 with Inspector Mode');
})();
"""


def get_overlay_init_script() -> str:
    """오버레이 초기화 스크립트 반환"""
    return OVERLAY_JS


def get_add_request_script(
    method: str,
    url: str,
    endpoint: str,
    status: int | None = None,
    time_ms: float | None = None,
    size: str = "0 B",
    is_api: bool = False,
    response_body: str | None = None,
    curl: str = "",
    request_headers: dict | None = None,
    response_headers: dict | None = None,
) -> str:
    """요청 추가 스크립트 생성"""
    import json
    
    request_data = {
        "method": method,
        "url": url,
        "endpoint": endpoint,
        "status": status,
        "time": time_ms,
        "size": size,
        "isApi": is_api,
        "responseBody": response_body,
        "curl": curl,
        "requestHeaders": request_headers or {},
        "responseHeaders": response_headers or {},
    }
    
    return f"window.__nm_addRequest({json.dumps(request_data, ensure_ascii=False)});"


def get_update_request_script(
    url: str,
    status: int | None = None,
    time_ms: float | None = None,
    size: str = "0 B",
    is_api: bool = False,
    response_body: str | None = None,
    curl: str = "",
    request_headers: dict | None = None,
    response_headers: dict | None = None,
) -> str:
    """요청 업데이트 스크립트 생성"""
    import json
    
    updates = {
        "status": status,
        "time": time_ms,
        "size": size,
        "isApi": is_api,
        "responseBody": response_body,
        "curl": curl,
        "requestHeaders": request_headers or {},
        "responseHeaders": response_headers or {},
    }
    
    return f"window.__nm_updateRequest({json.dumps(url)}, {json.dumps(updates, ensure_ascii=False)});"
