# Third-party code in this folder

| File | Contains | Version | License |
|---|---|---|---|
| `d3-7.9.0.min.js` | d3 | 7.9.0 | ISC (`d3-LICENSE.txt`) |
| `hero3d.min.js` | Header scene from `../src/hero3d.jsx`, bundled with React 18.3.1, React DOM 18.3.1, three.js 0.169.0 and @react-three/fiber 8.17.10 | — | MIT (license headers kept at the end of the file; `react-LICENSE.txt`, `three-LICENSE.txt`) |
| `liquid-glass/container.js`, `liquid-glass/button.js` | Liquid Glass JS by Armagan Amcalar, github.com/dashersw/liquid-glass-js | commit 78cb6cc | MIT (`liquid-glass/LICENSE`) |

Rebuild `hero3d.min.js` after editing `../src/hero3d.jsx`:

    npm install react@18.3.1 react-dom@18.3.1 three@0.169.0 @react-three/fiber@8.17.10 esbuild@0.24.0
    npx esbuild src/hero3d.jsx --bundle --minify --format=iife --target=es2019 --define:process.env.NODE_ENV=\"production\" --legal-comments=eof --outfile=vendor/hero3d.min.js
