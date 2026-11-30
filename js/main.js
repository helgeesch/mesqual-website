document.addEventListener('DOMContentLoaded', () => {
    // --------------- State ---------------
    const state = {
        setup: 'synthetic',
        pipeline: 'explore',
    };

    // --------------- Config ---------------
    // One entry per analysis tab: code/analyze/{key}.py, previews/{key}.html,
    // the API reference page under docsBaseUrl and, if not the default, the iframe zoom.
    const docsBaseUrl = 'https://docs.mesqual.io/api_reference/';
    const defaultZoom = { preview: 0.8, fullscreen: 1.0 };
    const pipelines = {
        explore: { docs: 'datasets/#describe-a-dataset' },
        fetch: { docs: 'datasets/' },
        heat:  { docs: 'visualization/time_series_dashboard/', zoom: { preview: 0.45, fullscreen: 0.7 } },
        line:  { docs: 'utils/pandas_utils/flatten_df/' },
        map:   { docs: 'visualization/folium_viz_system/' },
    };

    // --------------- DOM refs ---------------
    const setupTabs       = document.getElementById('setup-tabs');
    const pipelineTabs    = document.getElementById('pipeline-tabs');
    const setupCodeEl     = document.getElementById('setup-code');
    const pipelineCodeEl  = document.getElementById('pipeline-code');
    const previewSpinner  = document.getElementById('preview-spinner');
    const previewFrame    = document.getElementById('preview-frame');
    const docsLink        = document.getElementById('docs-source-link');
    const fullscreenOverlay = document.getElementById('fullscreen-overlay');
    const fullscreenFrame   = document.getElementById('fullscreen-frame');
    const fullscreenBtn      = document.getElementById('fullscreen-btn');
    const fullscreenCloseBtn = document.getElementById('fullscreen-close');
    const fullscreenContent  = document.querySelector('.fullscreen-content');

    // Guard — bail if critical elements are missing
    if (!setupTabs || !pipelineTabs || !setupCodeEl || !pipelineCodeEl || !previewFrame) {
        console.error('Interactive demo: missing DOM elements');
        return;
    }

    // --------------- Syntax Highlighter ---------------
    function betterHighlight(code) {
        let html = code
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');

        // Step 1: Extract and protect comments
        const comments = [];
        html = html.replace(/(#.*$)/gm, (match) => {
            comments.push(match);
            return `###COMMENT_${comments.length - 1}###`;
        });

        // Step 2: Extract and protect strings
        const strings = [];
        html = html.replace(/("(?:[^"\\]|\\.)*")|('(?:[^'\\]|\\.)*')|("""[\s\S]*?""")|('''[\s\S]*?''')/g, (match) => {
            strings.push(match);
            return `###STRING_${strings.length - 1}###`;
        });

        // Step 3: Highlight remaining tokens
        html = html.replace(/\b(from|import|def|class|return|as|for|in|if|else|elif|while|try|except|finally|with|is|not|and|or|pass|break|continue|lambda|yield|True|False|None)\b/g,
            '<span class="keyword">$&</span>');
        html = html.replace(/\b([a-zA-Z_]\w*)\s*(?=\()/g, '<span class="function">$1</span>');
        html = html.replace(/\b(\d+\.?\d*)\b/g, '<span class="number">$&</span>');
        // Decorators last, so the keyword step does not see the class attribute of their span
        html = html.replace(/^(\s*)(@\w+)/gm, '$1<span class="decorator">$2</span>');

        // Step 4: Restore strings and comments
        html = html.replace(/###STRING_(\d+)###/g, (_, i) => `<span class="string">${strings[i]}</span>`);
        html = html.replace(/###COMMENT_(\d+)###/g, (_, i) => `<span class="comment">${comments[i]}</span>`);

        return html;
    }

    // --------------- Typewriter Engine ---------------
    let typewriterAnimId = null;

    function cancelTypewriter() {
        if (typewriterAnimId) {
            cancelAnimationFrame(typewriterAnimId);
            typewriterAnimId = null;
        }
    }

    /**
     * Progressively reveals the visible text inside `element` whose innerHTML
     * has already been set to `html`.  HTML tags appear instantly; only the
     * text-node characters are "typed" one by one over `duration` ms.
     * A blinking cursor is shown via the CSS class `typing` on the element.
     */
    function typewriteHTML(element, html, duration) {
        if (duration === undefined) duration = 500;
        cancelTypewriter();

        // Set full highlighted DOM structure, then blank every text node
        element.innerHTML = html;
        element.classList.add('typing');

        const textEntries = [];
        const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT, null, false);
        let node;
        while ((node = walker.nextNode())) {
            textEntries.push({ node: node, fullText: node.textContent });
            node.textContent = '';
        }

        const totalChars = textEntries.reduce(function (sum, e) { return sum + e.fullText.length; }, 0);
        if (totalChars === 0) {
            element.classList.remove('typing');
            return Promise.resolve();
        }

        var charDelay = duration / totalChars;

        return new Promise(function (resolve) {
            var startTime = null;

            function step(timestamp) {
                if (!startTime) startTime = timestamp;
                var target = Math.min(
                    Math.floor((timestamp - startTime) / charDelay),
                    totalChars
                );

                var charsLeft = target;
                for (var i = 0; i < textEntries.length; i++) {
                    var entry = textEntries[i];
                    var len = entry.fullText.length;
                    if (charsLeft >= len) {
                        entry.node.textContent = entry.fullText;
                        charsLeft -= len;
                    } else if (charsLeft > 0) {
                        entry.node.textContent = entry.fullText.substring(0, charsLeft);
                        charsLeft = 0;
                    } else {
                        entry.node.textContent = '';
                    }
                }

                if (target >= totalChars) {
                    element.classList.remove('typing');
                    typewriterAnimId = null;
                    resolve();
                } else {
                    typewriterAnimId = requestAnimationFrame(step);
                }
            }

            typewriterAnimId = requestAnimationFrame(step);
        });
    }

    // --------------- Code loading ---------------
    // Highlighted code of a snippet file, or a highlighted comment if it fails to load.
    async function loadCodeHtml(path) {
        try {
            const r = await fetch(path);
            return betterHighlight(r.ok ? await r.text() : `# File not found: ${path}`);
        } catch (_) {
            return betterHighlight(`# Error loading ${path}`);
        }
    }

    // Setup code (always instant)
    async function loadSetupCode() {
        setupCodeEl.innerHTML = await loadCodeHtml(`code/setup/${state.setup}.py`);
    }

    async function writePipelineCode(html, animate) {
        if (animate) {
            await typewriteHTML(pipelineCodeEl, html, 1000);
        } else {
            cancelTypewriter();
            pipelineCodeEl.classList.remove('typing');
            pipelineCodeEl.innerHTML = html;
        }
    }

    // --------------- Preview (lazy) ---------------
    function showPreviewSpinner() {
        previewSpinner.classList.add('active');
        previewFrame.classList.remove('loaded');
    }

    // Load the preview of the current pipeline into an iframe, zoomed for 'preview' or 'fullscreen'
    function showPreviewIn(frame, kind) {
        const scale = (pipelines[state.pipeline].zoom || defaultZoom)[kind];
        frame.style.transform = `scale(${scale})`;
        frame.style.width  = `${100 / scale}%`;
        frame.style.height = `${100 / scale}%`;
        frame.src = `previews/${state.pipeline}.html`;
    }

    previewFrame.addEventListener('load', () => {
        if (previewFrame.src && !previewFrame.src.endsWith('about:blank')) {
            previewSpinner.classList.remove('active');
            previewFrame.classList.add('loaded');
        }
    });

    // --------------- Source links ---------------
    function updateSourceLinks() {
        if (docsLink) {
            docsLink.href = docsBaseUrl + pipelines[state.pipeline].docs;
        }
    }

    // --------------- Tab highlighting ---------------
    function updateActiveTabs() {
        setupTabs.querySelectorAll('.tab-button').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.setup === state.setup);
        });
        pipelineTabs.querySelectorAll('.tab-button').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.pipeline === state.pipeline);
        });
    }

    // --------------- Event: Setup tab (instant, no typewriter) ---------------
    setupTabs.addEventListener('click', (e) => {
        if (e.target.tagName !== 'BUTTON' || !e.target.dataset.setup) return;
        const next = e.target.dataset.setup;
        if (next === state.setup) return;

        state.setup = next;
        loadSetupCode();
        // The analysis pane keeps its code and preview (flag names of the synthetic platform)
        updateActiveTabs();
    });

    // --------------- Show the current pipeline: code (typed if animate), then spinner and preview ---------------
    // Each call gets an id. After each wait, and in the timer, a call stops if a newer call has started.
    let showId = 0;

    async function showPipeline(animate) {
        const id = ++showId;
        updateSourceLinks();
        updateActiveTabs();

        const html = await loadCodeHtml(`code/analyze/${state.pipeline}.py`);
        if (id !== showId) return;
        await writePipelineCode(html, animate);
        if (id !== showId) return;

        // Show the spinner, then load the iframe after a brief pause
        showPreviewSpinner();
        setTimeout(() => {
            if (id !== showId) return;
            showPreviewIn(previewFrame, 'preview');
        }, 400);
    }

    // --------------- Event: Pipeline tab ---------------
    pipelineTabs.addEventListener('click', (e) => {
        if (e.target.tagName !== 'BUTTON' || !e.target.dataset.pipeline) return;
        const next = e.target.dataset.pipeline;
        if (next === state.pipeline) return;

        state.pipeline = next;
        showPipeline(true);
    });

    // --------------- Fullscreen ---------------
    function openFullscreen() {
        if (!fullscreenOverlay) return;
        showPreviewIn(fullscreenFrame, 'fullscreen');
        fullscreenOverlay.classList.add('active');
        document.body.style.overflow = 'hidden';
    }

    function closeFullscreen() {
        if (!fullscreenOverlay) return;
        fullscreenOverlay.classList.remove('active');
        document.body.style.overflow = '';
        fullscreenFrame.src = 'about:blank';
    }

    if (fullscreenBtn) fullscreenBtn.addEventListener('click', openFullscreen);
    if (fullscreenCloseBtn) fullscreenCloseBtn.addEventListener('click', closeFullscreen);
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && fullscreenOverlay && fullscreenOverlay.classList.contains('active')) {
            closeFullscreen();
        }
    });

    // --------------- Initial Load: default tabs, code without typewriter ---------------
    loadSetupCode();
    showPipeline(false);

    // --------------- Extension cards: load code/extend/*.py, then highlight ---------------
    document.querySelectorAll('.extension-code pre code[data-src]').forEach(async (el) => {
        el.innerHTML = await loadCodeHtml(el.dataset.src);
    });
});
