# Demo kit: show the work without giving it away

## For demo websites
Add this line just before `</body>` in the client's demo site:

```html
<script src="https://YOUR-SITE.netlify.app/demo-kit/watermark.js"></script>
```

It adds a "Demo by WeeekOne · not for use until approved and paid" banner at the top and a faint repeating "DEMO · WeeekOne" watermark over the whole page. The page still works, so the client can scroll and tap around. Host demos on your own Netlify account, and delete them after about 7 days or once the client decides. Take the line out only after the invoice is paid.

## For screenshots and screen recordings
Lay `watermark-phone.png` (1080×1920) or `watermark-desktop.png` (1920×1080) over the screenshot in any photo or video app (Canva, CapCut, Photos markup). They're transparent except for the watermark. To change them, edit and run `node demo-kit/make-watermarks.cjs`.

## The rule
Show everything, hand over nothing until they pay: the final site on their domain, logo files, Google listing setup and Instagram setup all come after payment.
