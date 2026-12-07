/** @odoo-module **/

import { router, routerBus } from "@web/core/browser/router";
import { browser } from "@web/core/browser/browser";

const PREFIX = "/rialkg";

const origStateToUrl = router.stateToUrl.bind(router);
const origUrlToState = router.urlToState.bind(router);

function rewriteOdooPrefix(url) {
    if (url === "/odoo") {
        return PREFIX;
    }
    if (url.startsWith("/odoo/") || url.startsWith("/odoo?")) {
        return PREFIX + url.slice(5);
    }
    return url;
}

router.stateToUrl = function (stateObj) {
    return rewriteOdooPrefix(origStateToUrl(stateObj));
};

router.urlToState = function (urlObj) {
    const path = urlObj.pathname;
    if (path === PREFIX || path.startsWith(PREFIX + "/")) {
        const mapped = new URL(urlObj.href);
        mapped.pathname = "/odoo" + path.slice(PREFIX.length);
        return origUrlToState(mapped);
    }
    return origUrlToState(urlObj);
};

// Re-sync initial router state when loaded directly on /rialkg/... (startRouter ran before this module loaded)
const currentPath = browser.location.pathname;
if (currentPath === PREFIX || currentPath.startsWith(PREFIX + "/")) {
    const parsedState = router.urlToState(new URL(browser.location.href));
    router.replaceState(parsedState, { sync: true, replace: true });
} else if (currentPath === "/odoo" || currentPath.startsWith("/odoo/")) {
    router.replaceState(router.current, { sync: true, replace: true });
}

// Intercept internal /rialkg and /odoo anchor clicks when running under /rialkg
browser.addEventListener("click", (ev) => {
    if (ev.defaultPrevented || ev.target.closest("[contenteditable]")) {
        return;
    }
    const a = ev.target.closest("a");
    const href = a?.getAttribute("href");
    if (!href || href.startsWith("#")) {
        return;
    }
    let url;
    try {
        url = new URL(a.href);
    } catch {
        return;
    }
    if (
        browser.location.host === url.host &&
        browser.location.pathname.startsWith(PREFIX) &&
        (["/web", "/odoo", PREFIX].includes(url.pathname) ||
            url.pathname.startsWith("/odoo/") ||
            url.pathname.startsWith(PREFIX + "/")) &&
        a.target !== "_blank"
    ) {
        ev.preventDefault();
        if (url.pathname === "/odoo" || url.pathname.startsWith("/odoo/")) {
            url.pathname = PREFIX + url.pathname.slice(5);
        }
        const clickedState = router.urlToState(url);
        router.pushState(clickedState, { sync: true, replace: true });
        if (url.hash) {
            browser.history.replaceState({ nextState: router.current }, "", url.href);
        }
        Promise.resolve().then(() => routerBus.trigger("ROUTE_CHANGE"));
    }
});
