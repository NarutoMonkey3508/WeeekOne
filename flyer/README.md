# WeeekOne flyer

`weeekone-flyer.pdf` is ready to print on US Letter (8.5 × 11 in). `weeekone-flyer.png` is for sharing online.

The QR code currently goes to Instagram (@weeek.one). When the website is live, point it at the site:

```sh
cd flyer && npm install   # once
node make-flyer.cjs https://YOUR-SITE.netlify.app/#business
```

The script checks that the QR code scans in the finished flyer before saving. Edit the words in `flyer.html`.

Printing tips: print in colour on thicker paper (card stock, about 65–80 lb). For more flyers per page and less ink, print at "2 pages per sheet" (half-letter size); the QR code still scans at that size. Test-scan one printed copy with your phone before printing a pile.
