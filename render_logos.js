const fs = require('fs');
const path = require('path');
const { Resvg } = require('@resvg/resvg-js');

const MAP = {
  claude: 'claude',
  deepseek: 'deepseek',
  chatgpt: 'openai',
  gemini: 'gemini',
  glm: 'zai',
  grok: 'grok',
  kimi: 'kimi',
  qwen: 'qwen',
};

const OUT = path.join(__dirname, 'logo');
const SIZE = 512;

for (const [key, slug] of Object.entries(MAP)) {
  let svg = fs.readFileSync(path.join(OUT, `${slug}.svg`), 'utf8');
  // 统一成纯白填充、透明底
  svg = svg.replace(/fill="currentColor"/g, 'fill="#ffffff"');
  svg = svg.replace(/fill-rule="evenodd"/g, 'fill-rule="evenodd"');
  // 去掉 1em 尺寸，交给 fitTo 控制
  svg = svg.replace(/\sheight="1em"/g, '').replace(/\swidth="1em"/g, '');

  const r = new Resvg(svg, {
    fitTo: { mode: 'width', value: SIZE },
    background: 'rgba(0,0,0,0)',
  });
  const png = r.render().asPng();
  fs.writeFileSync(path.join(OUT, `${key}.png`), png);
  const img = r.render();
  console.log(`${key.padEnd(9)} <- ${slug.padEnd(9)} ${img.width}x${img.height}  ${png.length} bytes`);
}
