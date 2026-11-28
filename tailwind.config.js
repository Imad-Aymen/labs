/** Tailwind build config (optional rebuild: ./tailwindcss -c tailwind.config.js -i tailwind/input.css -o labs/static/labs/css/tailwind.css --minify) */
module.exports = {
  content: [
    './templates/**/*.html',
    './labs/templates/**/*.html',
    './labs/content/**/*.html',
    './labs/static/labs/js/**/*.js',
    './labs/offensive/**/*.py',
    './labs/defensive/**/*.py',
  ],
  theme: {
    extend: {
      colors: {
        thm: {
          bg: '#0b1120', panel: '#141c2f', card: '#1c2538', card2: '#212c42',
          line: '#2c3850', muted: '#9ca8bd', lime: '#a3ea2a', green: '#88cc14',
          amber: '#ffb547', red: '#ff4d4f', blue: '#2c83ff',
        },
      },
      fontFamily: {
        sans: ["'El Messiri'", 'Ubuntu', 'system-ui', 'sans-serif'],
        mono: ['"Ubuntu Mono"', 'ui-monospace', 'monospace'],
      },
    },
  },
  plugins: [],
};
