"""Render the «Na Vida Real» documents (docs.html) to 1600x898 masters + word boxes (boxes.json)."""
import asyncio, json, os
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); OUT='/home/claude/work/vida'; os.makedirs(OUT,exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1600,'height':898})
        await pg.goto('file://'+HERE+'/docs.html'); await pg.wait_for_timeout(500)
        boxes={}
        for i in range(1,7):
            el=pg.locator(f'#p{i}'); await el.screenshot(path=f'{OUT}/bvp{i}.png')
            boxes[i-1]=await pg.evaluate(f"""(()=>{{const s=document.getElementById('p{i}').getBoundingClientRect();const r={{}};
              document.querySelectorAll('#p{i} [data-k]').forEach(e=>{{for(const c of e.getClientRects()){{(r[e.dataset.k]=r[e.dataset.k]||[]).push([c.left-s.left,c.top-s.top,c.width,c.height])}}}});return r}})()""")
        json.dump(boxes,open(f'{OUT}/boxes.json','w'),indent=0); await b.close()
asyncio.run(main())
