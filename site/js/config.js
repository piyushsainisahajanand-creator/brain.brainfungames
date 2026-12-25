// Google IDs. On localhost the site runs in preview mode: ad boxes are
// labelled placeholders and ad breaks are skipped.
window.BFG_CONFIG = {
    adClient: 'ca-pub-3425709319024255', // also in the <head> script (build.py)
    units: {
        bfg_quiz_home: { slot: '8260382248' },
        bfg_quiz_start: { slot: '3023533286', fixed: true },
        bfg_top: { slot: '6947300571' },
        bfg_result: { slot: '3008055566', fixed: true },
        bfg_content: { slot: '4017371550' },
    },
    gtmId: '',          // Google Tag Manager, e.g. 'GTM-XXXXXXX'
    testAds: false,     // true = Google test ads for H5 ad breaks
};
