/* WeeekOne demo watermark.
   Add this one line just before </body> in any demo website:
     <script src="https://YOUR-SITE.netlify.app/demo-kit/watermark.js"></script>
   It adds a "Demo by WeeekOne" banner at the top and a faint repeating watermark over the page.
   Remove the line only after the client has paid. */
(function () {
  if (document.getElementById('weeekone-demo')) return;
  var css = '' +
    '#weeekone-demo-bar{position:fixed;left:0;right:0;top:0;z-index:2147483647;display:flex;align-items:center;justify-content:center;gap:10px;' +
    'padding:10px 14px;background:#02070A;color:#fff;font:700 14px/1.3 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;text-align:center;box-shadow:0 4px 16px rgba(0,0,0,.25)}' +
    '#weeekone-demo-bar b{color:#FC734D}' +
    '#weeekone-demo{position:fixed;inset:0;z-index:2147483646;pointer-events:none;opacity:.13;' +
    'background-image:url("data:image/svg+xml;utf8,' + encodeURIComponent(
      '<svg xmlns="http://www.w3.org/2000/svg" width="360" height="220">' +
      '<text x="20" y="130" transform="rotate(-28 180 110)" font-family="Arial,Helvetica,sans-serif" font-size="30" font-weight="800" fill="#02070A">DEMO · WeeekOne</text></svg>'
    ) + '");background-repeat:repeat}' +
    'html.weeekone-demo-on{padding-top:42px}' +
    '@media print{body{display:none!important}}';
  var style = document.createElement('style'); style.textContent = css; document.head.appendChild(style);
  var bar = document.createElement('div'); bar.id = 'weeekone-demo-bar';
  bar.innerHTML = '<span><b>Demo</b> by WeeekOne · not for use until approved and paid</span>';
  var mark = document.createElement('div'); mark.id = 'weeekone-demo'; mark.setAttribute('aria-hidden', 'true');
  document.documentElement.classList.add('weeekone-demo-on');
  document.body.appendChild(mark); document.body.appendChild(bar);
})();
