// Ads: AdSense display units plus H5 Games ad breaks (interstitial and rewarded).
(function () {
    const cfg = window.BFG_CONFIG || {};
    const local = ['localhost', '127.0.0.1'].includes(location.hostname);
    const live = Boolean(cfg.adClient) && !local;
    let ready = false;

    function loadScript(src, attrs) {
        const s = document.createElement('script');
        s.async = true;
        s.src = src;
        Object.entries(attrs || {}).forEach(([k, v]) => s.setAttribute(k, v));
        document.head.appendChild(s);
    }

    if (cfg.gtmId) {
        window.dataLayer = window.dataLayer || [];
        window.dataLayer.push({ 'gtm.start': Date.now(), event: 'gtm.js' });
        loadScript('https://www.googletagmanager.com/gtm.js?id=' + encodeURIComponent(cfg.gtmId));
    }

    window.adsbygoogle = window.adsbygoogle || [];
    window.adBreak = window.adConfig = function (options) {
        window.adsbygoogle.push(options);
    };

    // adsbygoogle.js itself is in the <head> of every page.
    if (live) {
        if (cfg.testAds) document.documentElement.setAttribute('data-adbreak-test', 'on');
        window.adConfig({ preloadAdBreaks: 'on', sound: 'off', onReady: function () { ready = true; } });
    }

    window.bfgInterstitial = function (name, done) {
        const complete = typeof done === 'function' ? done : function () {};
        if (!ready) return complete({ breakStatus: 'notReady' });
        let finished = false;
        const finish = function (info) {
            if (finished) return;
            finished = true;
            complete(info || { breakStatus: 'other' });
        };
        try {
            window.adBreak({ type: 'next', name: name, beforeAd: function () {}, afterAd: function () {}, adBreakDone: finish });
        } catch (error) {
            finish({ breakStatus: 'error' });
        }
    };

    window.bfgRewarded = function (name, callbacks) {
        const handlers = callbacks || {};
        // Preview mode: grant the reward so the whole flow can be tried.
        if (!live) return setTimeout(function () { handlers.viewed?.({ breakStatus: 'preview' }); }, 300);
        if (!ready) return handlers.unavailable?.({ breakStatus: 'notReady' });
        let settled = false;
        const settle = function (type, info) {
            if (settled) return;
            settled = true;
            handlers[type]?.(info || {});
        };
        try {
            window.adBreak({
                type: 'reward',
                name: name,
                beforeReward: function (showAdFn) { showAdFn(); },
                adViewed: function () { settle('viewed', { breakStatus: 'viewed' }); },
                adDismissed: function () { settle('dismissed', { breakStatus: 'dismissed' }); },
                afterAd: function () {},
                adBreakDone: function (info) { if (!settled) settle('unavailable', info); },
            });
        } catch (error) {
            settle('unavailable', { breakStatus: 'error' });
        }
    };

    document.addEventListener('DOMContentLoaded', function () {
        document.querySelectorAll('[data-bfg-ad]').forEach(function (box) {
            const name = box.dataset.bfgAd;
            const unit = (cfg.units || {})[name];
            if (!unit) return;
            box.style.width = '100%';
            box.style.textAlign = 'center';
            if (!live) {
                const hold = document.createElement('div');
                hold.textContent = name + ' (' + unit.slot + ')';
                hold.style.cssText = 'display:inline-flex;align-items:center;justify-content:center;border:1px dashed #cbd5e1;font-size:12px;height:' + (unit.fixed ? '250px;width:300px' : '100px;width:94%');
                box.appendChild(hold);
                return;
            }
            const ins = document.createElement('ins');
            ins.className = 'adsbygoogle';
            ins.dataset.adClient = cfg.adClient;
            ins.dataset.adSlot = unit.slot;
            if (unit.fixed) {
                ins.style.cssText = 'display:inline-block;width:300px;height:250px;min-height:250px';
            } else {
                ins.style.display = 'block';
                ins.dataset.adFormat = 'auto';
                ins.dataset.fullWidthResponsive = 'true';
            }
            box.appendChild(ins);
            try {
                window.adsbygoogle.push({});
            } catch (error) {
                console.warn('Display ad could not be requested.', error);
            }
        });
    });
})();
