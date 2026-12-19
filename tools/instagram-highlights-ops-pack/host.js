// Only for a first-party document with an approved analytics and capture endpoint.
// Gumroad's sandbox does not permit these external scripts.
if (window.top === window && location.protocol === 'https:' &&
    !/(^|\.)gumroad\.com$/.test(location.hostname) && !/^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname)) {
  window.dataLayer.push({'gtm.start': Date.now(), event:'gtm.js'});
  const gtm = document.createElement('script');
  gtm.async = true;
  gtm.src = 'https://www.googletagmanager.com/gtm.js?id=GTM-PQG7BMFT';
  document.head.append(gtm);
  const capture = document.createElement('script');
  capture.src = '/api/public/capture/widget.js';
  capture.dataset.source = 'tool-instagram-highlights-ops-pack';
  document.querySelector('.guide').append(capture);
}
