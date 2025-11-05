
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
            handleIframeSwitch(event);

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
            handleIframeSwitch(event);

            const target = event.target;
            const bestSelector = findBestSelector(target);

            recordInteraction({
                type: 'input',
                timestamp: new Date().toISOString(),
                url: window.location.href,
                target: {
                    tagName: target.tagName,
                    selector: getCssSelector(target),
                    bestSelector: bestSelector.primary,
                    id: target.id || null,
                    name: target.name || null,
                    placeholder: target.placeholder || null,
                    inputType: target.type || null
                },
                payload: {
                    value: target.value,
                    checked: target.checked
                }
            });
        },

        change: (event) => {
            handleIframeSwitch(event);

            const target = event.target;
            const bestSelector = findBestSelector(target);

            // Handle SELECT dropdown changes
            if (target.tagName === 'SELECT') {
                const selectedOption = target.options[target.selectedIndex];
                const allOptions = Array.from(target.options).map(opt => ({
                    value: opt.value,
                    text: opt.text,
                    index: opt.index
                }));

                recordInteraction({
                    type: 'select',
                    timestamp: new Date().toISOString(),
                    url: window.location.href,
                    target: {
                        tagName: target.tagName,
                        selector: getCssSelector(target),
                        bestSelector: bestSelector.primary,
                        id: target.id || null,
                        name: target.name || null
                    },
                    payload: {
                        selectedValue: selectedOption ? selectedOption.value : null,
                        selectedText: selectedOption ? selectedOption.text : null,
                        selectedIndex: target.selectedIndex,
                        allOptions: allOptions,
                        optionsCount: target.options.length
                    }
                });
            }
            // Handle checkbox/radio changes
            else if (target.type === 'checkbox' || target.type === 'radio') {
                recordInteraction({
                    type: 'change',
                    timestamp: new Date().toISOString(),
                    url: window.location.href,
                    target: {
                        tagName: target.tagName,
                        selector: getCssSelector(target),
                        bestSelector: bestSelector.primary,
                        id: target.id || null,
                        name: target.name || null,
                        inputType: target.type
                    },
                    payload: {
                        checked: target.checked,
                        value: target.value
                    }
                });
            }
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

    // ========================================================================
    // Iframe Context Tracking
    // ========================================================================

    let currentIframePath = [];

    function getIframeIdentifier(iframeElement) {
        if (iframeElement.name) {
            return { type: 'name', value: iframeElement.name };
        }
        if (iframeElement.id) {
            return { type: 'id', value: iframeElement.id };
        }

        // Fallback to index-based identification
        const parentDoc = iframeElement.ownerDocument;
        if (parentDoc) {
            const iframes = Array.from(parentDoc.getElementsByTagName('iframe'));
            const index = iframes.indexOf(iframeElement);
            if (index !== -1) {
                return { type: 'index', value: index };
            }
        }
        return null;
    }

    function getIframePath(targetWindow) {
        const path = [];
        if (targetWindow === window.top) {
            return path; // Empty path = top-level document
        }

        let currentWindow = targetWindow;
        while (currentWindow !== window.top) {
            try {
                const parentWindow = currentWindow.parent;
                const frameElement = Array.from(parentWindow.document.getElementsByTagName('iframe')).find(
                    frame => frame.contentWindow === currentWindow
                );

                if (frameElement) {
                    const identifier = getIframeIdentifier(frameElement);
                    if (identifier) {
                        path.unshift(identifier);
                    }
                }
                currentWindow = parentWindow;
            } catch (e) {
                // Cross-origin error - stop traversal
                break;
            }
        }
        return path;
    }

    function handleIframeSwitch(event) {
        const target = event.target;
        const ownerDoc = target.ownerDocument;
        if (!ownerDoc) return;

        const targetWindow = ownerDoc.defaultView;
        if (!targetWindow) return;

        const newPath = getIframePath(targetWindow);

        if (JSON.stringify(newPath) !== JSON.stringify(currentIframePath)) {
            recordInteraction({
                type: 'iframe_switch',
                timestamp: new Date().toISOString(),
                url: targetWindow.location.href,
                payload: {
                    path: newPath,
                    switchToDefault: newPath.length === 0
                }
            });
            currentIframePath = newPath;
        }
    }

    // ========================================================================
    // Custom Dropdown (combobox/listbox) Interaction Tracking
    // ========================================================================

    let activeCustomDropdown = null;

    function cleanupActiveDropdown() {
        if (activeCustomDropdown) {
            if (activeCustomDropdown.observer) {
                activeCustomDropdown.observer.disconnect();
            }
            activeCustomDropdown = null;
        }
    }

    function handleOptionClick(option) {
        if (!activeCustomDropdown) return;

        const selectedOptionText = option.textContent.trim();
        const selectedOptionSelector = getCssSelector(option);

        let listbox = null;
        const controlledId = activeCustomDropdown.button.getAttribute('aria-controls');

        // Strategy 1: Use aria-controls to find the listbox
        if (controlledId) {
            const controlledElement = document.getElementById(controlledId);
            if (controlledElement && controlledElement.getAttribute('role') === 'listbox' && controlledElement.contains(option)) {
                listbox = controlledElement;
            }
        }

        // Strategy 2: Fallback to traversing the DOM upwards
        if (!listbox) {
            listbox = option.closest('[role="listbox"]');
        }

        let availableOptions = [];
        if (listbox) {
            const options = listbox.querySelectorAll('[role="option"]');
            availableOptions = Array.from(options).map(opt => ({
                text: opt.textContent.trim(),
                selector: getCssSelector(opt)
            }));
        }

        recordInteraction({
            type: 'custom_dropdown_select',
            timestamp: new Date().toISOString(),
            url: window.location.href,
            target: {
                tagName: activeCustomDropdown.button.tagName,
                selector: getCssSelector(activeCustomDropdown.button),
                bestSelector: activeCustomDropdown.buttonSelector,
                id: activeCustomDropdown.button.id || null,
                role: 'combobox'
            },
            payload: {
                dropdownButtonSelector: activeCustomDropdown.buttonSelector,
                selectedOptionText: selectedOptionText,
                selectedOptionSelector: selectedOptionSelector,
                availableOptions: availableOptions,
                optionsCount: availableOptions.length
            }
        });

        cleanupActiveDropdown();
    }

    function handleComboboxClick(combobox) {
        // If another dropdown was already being tracked, clean it up first
        if (activeCustomDropdown && activeCustomDropdown.button !== combobox) {
            cleanupActiveDropdown();
        }

        // If the same combobox is clicked again, let the observer handle it
        if (activeCustomDropdown) return;

        const bestSelector = findBestSelector(combobox);
        activeCustomDropdown = {
            button: combobox,
            buttonSelector: bestSelector.primary,
            observer: null,
        };

        const observer = new MutationObserver((mutationsList) => {
            for (const mutation of mutationsList) {
                if (mutation.type === 'attributes' && mutation.attributeName === 'aria-expanded') {
                    const isExpanded = combobox.getAttribute('aria-expanded') === 'true';
                    if (!isExpanded) {
                        // Dropdown was closed without a selection
                        cleanupActiveDropdown();
                    }
                }
            }
        });

        observer.observe(combobox, { attributes: true });
        activeCustomDropdown.observer = observer;
    }

    function handleDropdownInteraction(event) {
        const target = event.target;

        // Use closest() to find the relevant element
        const combobox = target.closest('[role="combobox"]');
        const option = target.closest('[role="option"]');

        if (combobox) {
            handleComboboxClick(combobox);
        } else if (option && activeCustomDropdown) {
            handleOptionClick(option);
        }
    }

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
        document.addEventListener('change', eventHandlers.change, { capture: true });
        document.addEventListener('keydown', eventHandlers.keydown, { capture: true });
        window.addEventListener('scroll', eventHandlers.scroll, { capture: true });
        document.addEventListener('mouseover', eventHandlers.mouseover, { capture: true });

        // Custom dropdown tracking
        document.addEventListener('click', handleDropdownInteraction, { capture: true });

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });

        window.interactionMonitor = {
            stop: () => {
                document.removeEventListener('click', eventHandlers.click, true);
                document.removeEventListener('input', eventHandlers.input, true);
                document.removeEventListener('change', eventHandlers.change, true);
                document.removeEventListener('keydown', eventHandlers.keydown, true);
                window.removeEventListener('scroll', eventHandlers.scroll, true);
                document.removeEventListener('mouseover', eventHandlers.mouseover, true);
                document.removeEventListener('click', handleDropdownInteraction, true);
                observer.disconnect();
                cleanupActiveDropdown();
                delete window.interactionMonitor;
            }
        };
    }

    start();
})();
