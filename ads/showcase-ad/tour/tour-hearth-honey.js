const { scroll, glide } = require('./helpers');
module.exports = async (p, mark) => {
  await p.mouse.move(200, 300);
  await p.reload({ waitUntil: 'load' }); await p.evaluate(() => document.documentElement.style.scrollBehavior = 'auto');
  mark('stack'); await glide(p, 200, 300, 1100, 700, 1300); await glide(p, 1100, 700, 700, 200, 700);
  await scroll(p, ['#day', -300], 900);
  mark('day'); await scroll(p, ['#day', 0], 400);
  await scroll(p, ['#counter', -1000], 2600);
  mark('flip'); await scroll(p, ['#counter', 40], 700);
  for (const n of [2, 4, 7]) { const it = await (await p.$(`#grid .item:nth-child(${n})`)).boundingBox(); await p.mouse.click(it.x + it.width / 2, it.y + it.height / 3); await p.waitForTimeout(350); }
  await p.waitForTimeout(500);
  await p.click('#filters button[data-f="pastry"]'); await p.waitForTimeout(800);
  mark('story'); await scroll(p, ['#story', 0], 1000); await p.waitForTimeout(500);
  mark('order'); await scroll(p, ['#order', 60], 800);
  for (const i of [0, 2, 3]) { const b = await (await p.$(`#lines button[data-i="${i}"][data-d="1"]`)).boundingBox(); await p.mouse.click(b.x + 17, b.y + 17); await p.waitForTimeout(280); }
  await p.waitForTimeout(400);
  mark('visit'); await scroll(p, 1e6, 1200); await p.waitForTimeout(500);
};
