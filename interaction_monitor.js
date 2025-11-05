
(function() {
    if (window.interactionMonitor) {
        return;
    }

    const DEBOUNCE_TIME = {
        SCROLL: 200,
        HOVER: 300,
    };

    let scrollTimeout;
    let hoverTimeout;

    function debounce(func, delay) {
        let timeout;
        return function(...args) {
            const context = this;
            clearTimeout(timeout);
            timeout = setTimeout(() => func.apply(context, args), delay);
        };
    }

    function throttle(func, limit) {
        let inThrottle;
        return function(...args) {
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }

    function getCssSelector(el) {
        if (!(el instanceof Element)) return;
        const path = [];
        while (el.nodeType === Node.ELEMENT_NODE) {
            let selector = el.nodeName.toLowerCase();
            if (el.id) {
                selector += '#' + el.id;
                path.unshift(selector);
                break;
            } else {
                let sib = el, nth = 1;
                while (sib = sib.previousElementSibling) {
                    if (sib.nodeName.toLowerCase() == selector)
                        nth++;
                }
                if (nth != 1)
                    selector += ":nth-of-type("+nth+")";
            }
            path.unshift(selector);
            el = el.parentNode;
        }
        return path.join(" > ");
    }

    function findBestSelector(el) {
        // Smart selector that finds parent with ID if available
        let current = el;
        let depth = 0;
        const maxDepth = 5; // Don't traverse too far up

        while (current && depth < maxDepth) {
            if (current.id) {
                return {
                    primary: `#${current.id}`,
                    tagWithId: `${current.tagName.toLowerCase()}#${current.id}`,
                    isParent: depth > 0,
                    depth: depth
                };
            }
            current = current.parentElement;
            depth++;
        }

        // Fallback to original element's selector
        return {
            primary: getCssSelector(el),
            tagWithId: null,
            isParent: false,
            depth: 0
        };
    }

    function recordInteraction(event) {
        if (!window.recordedInteractions) {
            window.recordedInteractions = [];
        }
        window.recordedInteractions.push(event);

        // Also store in localStorage to survive page reloads
        try {
            const stored = localStorage.getItem('_recorder_events');
            const events = stored ? JSON.parse(stored) : [];
            events.push(event);
            localStorage.setItem('_recorder_events', JSON.stringify(events));
        } catch (e) {
            // localStorage might be disabled
        }
    }

    const eventHandlers = {
        click: (event) => {
            const target = event.target;
            const bestSelector = findBestSelector(target);

            recordInteraction({
                type: 'click',
                timestamp: new Date().toISOString(),
                url: window.location.href,
                target: {
                    tagName: target.tagName,
                    selector: getCssSelector(target),
                    bestSelector: bestSelector.primary,
                    bestSelectorIsParent: bestSelector.isParent,
                    bestSelectorDepth: bestSelector.depth,
                    text: target.innerText ? target.innerText.substring(0, 100) : '',
                    id: target.id || null,
                    className: target.className || null,
                    href: target.href || null
                },
                payload: {
                    x: event.clientX,
                    y: event.clientY,
                    button: event.button
                }
            });
        },

        input: (event) => {
            const target = event.target;
            recordInteraction({
                type: 'input',
                timestamp: new Date().toISOString(),
                url: window.location.href,
                target: {
                    tagName: target.tagName,
                    selector: getCssSelector(target),
                    text: target.innerText ? target.innerText.substring(0, 100) : ''
                },
                payload: {
                    value: target.value,
                    checked: target.checked
                }
            });
        },

        scroll: throttle((event) => {
            recordInteraction({
                type: 'scroll',
                timestamp: new Date().toISOString(),
                url: window.location.href,
                target: {
                    tagName: 'window'
                },
                payload: {
                    scrollX: window.scrollX,
                    scrollY: window.scrollY
                }
            });
        }, DEBOUNCE_TIME.SCROLL),

        mouseover: debounce((event) => {
            const target = event.target;
            recordInteraction({
                type: 'hover',
                timestamp: new Date().toISOString(),
                url: window.location.href,
                target: {
                    tagName: target.tagName,
                    selector: getCssSelector(target),
                    text: target.innerText ? target.innerText.substring(0, 100) : ''
                },
                payload: {}  // Empty payload for hover events
            });
        }, DEBOUNCE_TIME.HOVER),

        keydown: (event) => {
            recordInteraction({
                type: 'keydown',
                timestamp: new Date().toISOString(),
                url: window.location.href,
                target: {
                    tagName: event.target.tagName,
                    selector: getCssSelector(event.target)
                },
                payload: {
                    key: event.key,
                    code: event.code,
                    ctrlKey: event.ctrlKey,
                    shiftKey: event.shiftKey,
                    altKey: event.altKey,
                    metaKey: event.metaKey
                }
            });
        }
    };

    const observer = new MutationObserver((mutations) => {
        mutations.forEach(mutation => {
            if (mutation.type === 'childList' && mutation.addedNodes.length > 0) {
                recordInteraction({
                    type: 'dom_change',
                    timestamp: new Date().toISOString(),
                    url: window.location.href,
                    payload: {
                        addedNodes: mutation.addedNodes.length,
                        removedNodes: mutation.removedNodes.length
                    }
                });
            }
        });
    });

    function start() {
        document.addEventListener('click', eventHandlers.click, { capture: true });
        document.addEventListener('input', eventHandlers.input, { capture: true });
        document.addEventListener('change', eventHandlers.input, { capture: true });
        document.addEventListener('keydown', eventHandlers.keydown, { capture: true });
        window.addEventListener('scroll', eventHandlers.scroll, { capture: true });
        document.addEventListener('mouseover', eventHandlers.mouseover, { capture: true });

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });

        window.interactionMonitor = {
            stop: () => {
                document.removeEventListener('click', eventHandlers.click, true);
                document.removeEventListener('input', eventHandlers.input, true);
                document.removeEventListener('change', eventHandlers.input, true);
                document.removeEventListener('keydown', eventHandlers.keydown, true);
                window.removeEventListener('scroll', eventHandlers.scroll, true);
                document.removeEventListener('mouseover', eventHandlers.mouseover, true);
                observer.disconnect();
                delete window.interactionMonitor;
            }
        };
    }

    start();
})();
