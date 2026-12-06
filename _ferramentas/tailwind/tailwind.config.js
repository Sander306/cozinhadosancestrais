// Gera assets/vendas.css a partir das classes usadas nas páginas de vendas.
// Rode na raiz do repositório:  npx -y tailwindcss@3.4.17 -c _ferramentas/tailwind/tailwind.config.js -i _ferramentas/tailwind/entrada.css -o assets/vendas.css --minify
module.exports = {
  content: ["./index.html", "./combo/index.html"],
  theme: {
    extend: {
      colors: {
        creme: { 50: '#FDFBF7', 100: '#FBF7F0', 200: '#F5ECE0', 300: '#EBDCCE' },
        terracota: { 500: '#D9532F', 600: '#C03E1B', 700: '#9B2C0E' },
        oliva: { 700: '#2E4C38', 800: '#223829', 900: '#17271C' },
        dourado: { 500: '#D4A346', 600: '#B88628' },
        texto: { principal: '#1A1C18', suave: '#3D4139' }
      },
      fontFamily: {
        serif: ['Merriweather', 'serif'],
        sans: ['"Plus Jakarta Sans"', 'sans-serif']
      }
    }
  }
};
